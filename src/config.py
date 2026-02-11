"""Configuration settings for X Stock Bot."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).parent.parent / ".env")


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # X API credentials
    X_API_KEY: str = ""
    X_API_SECRET: str = ""
    X_ACCESS_TOKEN: str = ""
    X_ACCESS_TOKEN_SECRET: str = ""

    # stock-prediction DB path
    STOCK_DB_PATH: str = str(
        Path.home() / "stock-prediction" / "data" / "db" / "stock.db"
    )

    # Logging
    LOG_LEVEL: str = "INFO"

    # Timezone
    TZ: str = "Asia/Tokyo"

    # Note URLs
    NOTE_URL_JA: str = "https://note.com/note_shi_toya/n/nfec0d30a4fcf"
    NOTE_URL_EN: str = "https://note.com/note_shi_toya/n/n1cd8ed799200"

    # Screening parameters
    MAX_POST_STOCKS: int = 5  # Max stocks to include in a single post
    MIN_SCORE: float = 60.0   # Minimum score to include

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
