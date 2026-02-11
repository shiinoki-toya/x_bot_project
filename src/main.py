#!/usr/bin/env python3
"""
X Stock Bot - Main Entry Point

Usage:
    python -m src.main screening    # Post morning screening results
    python -m src.main promote      # Post note promotion
    python -m src.main status       # Check DB status
    python -m src.main dry-run      # Preview all post types without posting
"""
import sys
import argparse
from loguru import logger

from src.config import settings
from src.x_client import XClient
from src.data_reader import DataReader
from src.templates.morning_screening import (
    format_morning_screening,
    format_morning_screening_compact,
)
from src.templates.note_promotion import get_promotion_tweet


def setup_logging():
    """Configure logging."""
    logger.remove()
    logger.add(
        sys.stdout,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan> - <level>{message}</level>"
        ),
        level=settings.LOG_LEVEL,
    )


def cmd_screening(args):
    """Post morning screening results."""
    reader = DataReader()
    client = XClient()

    # Get latest screening results
    summary = reader.get_latest_screening(
        max_results=settings.MAX_POST_STOCKS,
        min_score=settings.MIN_SCORE,
    )

    if not summary.stocks:
        logger.warning("No screening results to post")
        return

    # Format the tweet
    tweet = format_morning_screening(summary, settings.NOTE_URL_JA)

    if args.dry_run:
        client.dry_run(tweet)
    else:
        client.post_tweet(tweet)
        logger.info("Morning screening posted successfully!")


def cmd_promote(args):
    """Post note promotion."""
    client = XClient()

    # Get promotion tweet (auto-rotates variants)
    variant = args.variant if hasattr(args, "variant") and args.variant is not None else None
    tweet = get_promotion_tweet(variant=variant)

    if args.dry_run:
        client.dry_run(tweet)
    else:
        client.post_tweet(tweet)
        logger.info("Note promotion posted successfully!")


def cmd_status(args):
    """Check database status."""
    reader = DataReader()

    try:
        status = reader.check_db_status()

        print("\n📊 Database Status")
        print("=" * 40)

        sr = status.get("screening_results", {})
        print(f"Screening Results:")
        print(f"  Latest: {sr.get('latest_date', 'N/A')}")
        print(f"  Total:  {sr.get('total_records', 0)}")

        st = status.get("stocks", {})
        print(f"Stocks:   {st.get('total', 0)} registered")

        sl = status.get("signal_log", {})
        print(f"Signal Log:")
        print(f"  Latest: {sl.get('latest_date', 'N/A')}")
        print(f"  Total:  {sl.get('total_records', 0)}")

        print("=" * 40)
    except FileNotFoundError as e:
        logger.error(f"Database not found: {e}")
        print(f"\n❌ {e}")
        print(
            f"   DB Path: {settings.STOCK_DB_PATH}\n"
            f"   Make sure stock-prediction has been run and "
            f"   STOCK_DB_PATH in .env is correct."
        )


def cmd_dry_run(args):
    """Preview all post types without posting."""
    reader = DataReader()
    client = XClient()

    print("\n" + "=" * 60)
    print("🔍 DRY RUN - Preview All Post Types")
    print("=" * 60)

    # 1. Morning screening
    print("\n--- Morning Screening ---")
    try:
        summary = reader.get_latest_screening(
            max_results=settings.MAX_POST_STOCKS,
            min_score=settings.MIN_SCORE,
        )
        tweet = format_morning_screening(summary, settings.NOTE_URL_JA)
        client.dry_run(tweet)
    except Exception as e:
        print(f"  ❌ Error: {e}")

    # 2. Note promotions (all variants)
    from src.templates.note_promotion import get_promotion_tweet
    for i in range(5):
        print(f"\n--- Note Promotion (Variant {i+1}) ---")
        tweet = get_promotion_tweet(variant=i)
        client.dry_run(tweet)


def main():
    """Main entry point."""
    setup_logging()

    parser = argparse.ArgumentParser(
        description="X Stock Bot - Tweet stock screening results",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Screening command
    screening_parser = subparsers.add_parser(
        "screening", help="Post morning screening results"
    )
    screening_parser.add_argument(
        "--dry-run", action="store_true", help="Preview without posting"
    )

    # Promote command
    promote_parser = subparsers.add_parser(
        "promote", help="Post note promotion"
    )
    promote_parser.add_argument(
        "--dry-run", action="store_true", help="Preview without posting"
    )
    promote_parser.add_argument(
        "--variant", type=int, default=None, help="Specific variant (0-4)"
    )

    # Status command
    subparsers.add_parser("status", help="Check database status")

    # Dry-run command
    subparsers.add_parser("dry-run", help="Preview all post types")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    commands = {
        "screening": cmd_screening,
        "promote": cmd_promote,
        "status": cmd_status,
        "dry-run": cmd_dry_run,
    }

    try:
        commands[args.command](args)
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
