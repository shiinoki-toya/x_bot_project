"""Read screening results from stock-prediction's SQLite database."""
import sqlite3
from dataclasses import dataclass
from datetime import datetime, date
from pathlib import Path
from typing import Optional
from loguru import logger
from src.config import settings


@dataclass
class ScreeningStock:
    """A single stock from screening results."""
    code: str
    name: str
    score: float
    signal: str
    reasons: str
    indicators: str
    market: Optional[str] = None
    sector: Optional[str] = None


@dataclass
class ScreeningSummary:
    """Summary of today's screening results."""
    date: str
    stocks: list[ScreeningStock]
    total_screened: int


class DataReader:
    """Read data from stock-prediction's SQLite database."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or settings.STOCK_DB_PATH

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection."""
        db_file = Path(self.db_path)
        if not db_file.exists():
            raise FileNotFoundError(
                f"Database not found: {self.db_path}. "
                f"Make sure stock-prediction has been run at least once."
            )

        conn = sqlite3.connect(str(db_file))
        conn.row_factory = sqlite3.Row
        return conn

    def get_latest_screening(
        self,
        max_results: int = 5,
        min_score: float = 60.0,
        target_date: Optional[str] = None,
    ) -> ScreeningSummary:
        """
        Get the latest screening results.

        Args:
            max_results: Maximum number of stocks to return.
            min_score: Minimum score threshold.
            target_date: Specific date (YYYY-MM-DD). None = latest available.

        Returns:
            ScreeningSummary with top stocks.
        """
        conn = self._get_connection()
        try:
            # Determine the target date
            if target_date is None:
                cursor = conn.execute(
                    "SELECT MAX(date) FROM screening_results"
                )
                row = cursor.fetchone()
                if row is None or row[0] is None:
                    logger.warning("No screening results found in database")
                    return ScreeningSummary(
                        date=date.today().isoformat(),
                        stocks=[],
                        total_screened=0,
                    )
                target_date = row[0]

            logger.info(f"Reading screening results for date: {target_date}")

            # Get total count for the date
            cursor = conn.execute(
                "SELECT COUNT(*) FROM screening_results WHERE date = ?",
                (target_date,),
            )
            total_screened = cursor.fetchone()[0]

            # Get top stocks with names
            cursor = conn.execute(
                """
                SELECT
                    sr.code,
                    COALESCE(s.name, sr.code) as name,
                    sr.score,
                    sr.signal,
                    sr.reasons,
                    sr.indicators,
                    s.market,
                    s.sector
                FROM screening_results sr
                LEFT JOIN stocks s ON sr.code = s.code
                WHERE sr.date = ? AND sr.score >= ?
                ORDER BY sr.score DESC
                LIMIT ?
                """,
                (target_date, min_score, max_results),
            )

            stocks = []
            for row in cursor.fetchall():
                stocks.append(ScreeningStock(
                    code=row["code"],
                    name=row["name"],
                    score=row["score"],
                    signal=row["signal"] or "",
                    reasons=row["reasons"] or "",
                    indicators=row["indicators"] or "",
                    market=row["market"],
                    sector=row["sector"],
                ))

            logger.info(
                f"Found {len(stocks)} stocks with score >= {min_score} "
                f"(total screened: {total_screened})"
            )

            return ScreeningSummary(
                date=target_date,
                stocks=stocks,
                total_screened=total_screened,
            )

        finally:
            conn.close()

    def get_signal_performance(
        self, days: int = 7
    ) -> dict:
        """
        Get recent signal performance summary.

        Args:
            days: Number of days to look back.

        Returns:
            Performance summary dict.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                """
                SELECT
                    signal_type,
                    COUNT(*) as total,
                    AVG(return_1d) as avg_return_1d,
                    AVG(return_3d) as avg_return_3d,
                    SUM(CASE WHEN return_1d > 0 THEN 1 ELSE 0 END) as wins_1d
                FROM signal_log
                WHERE date >= date('now', ? || ' days')
                  AND return_1d IS NOT NULL
                GROUP BY signal_type
                """,
                (f"-{days}",),
            )

            results = {}
            for row in cursor.fetchall():
                results[row["signal_type"]] = {
                    "total": row["total"],
                    "avg_return_1d": row["avg_return_1d"],
                    "avg_return_3d": row["avg_return_3d"],
                    "win_rate": (
                        row["wins_1d"] / row["total"] * 100
                        if row["total"] > 0 else 0
                    ),
                }

            return results
        finally:
            conn.close()

    def check_db_status(self) -> dict:
        """
        Check database status and data freshness.

        Returns:
            Status dict with table info and latest dates.
        """
        conn = self._get_connection()
        try:
            status = {}

            # Check screening_results
            cursor = conn.execute(
                "SELECT MAX(date) as latest, COUNT(*) as total "
                "FROM screening_results"
            )
            row = cursor.fetchone()
            status["screening_results"] = {
                "latest_date": row["latest"],
                "total_records": row["total"],
            }

            # Check stocks
            cursor = conn.execute("SELECT COUNT(*) as total FROM stocks")
            row = cursor.fetchone()
            status["stocks"] = {"total": row["total"]}

            # Check signal_log
            cursor = conn.execute(
                "SELECT MAX(date) as latest, COUNT(*) as total "
                "FROM signal_log"
            )
            row = cursor.fetchone()
            status["signal_log"] = {
                "latest_date": row["latest"],
                "total_records": row["total"],
            }

            return status
        finally:
            conn.close()
