"""Tests for tweet templates."""
import pytest
from src.data_reader import ScreeningStock, ScreeningSummary
from src.templates.morning_screening import (
    format_morning_screening,
    format_morning_screening_compact,
    _format_date,
)
from src.templates.note_promotion import get_promotion_tweet
from src.templates.alert import format_alert_tweet


# --- Fixtures ---

@pytest.fixture
def sample_stocks():
    """Sample screening stocks for testing."""
    return [
        ScreeningStock(
            code="7203.T", name="トヨタ自動車", score=85.0,
            signal="strong_buy", reasons="テクニカル↑, 出来高↑",
            indicators="RSI=65, MACD=BUY",
        ),
        ScreeningStock(
            code="6758.T", name="ソニーグループ", score=78.0,
            signal="buy", reasons="ファンダ◎, ML予測↑",
            indicators="PE=15.2, ROE=12.5",
        ),
        ScreeningStock(
            code="4063.T", name="信越化学工業", score=72.0,
            signal="buy", reasons="テーマ株注目",
            indicators="MACD=BUY",
        ),
    ]


@pytest.fixture
def sample_summary(sample_stocks):
    """Sample screening summary for testing."""
    return ScreeningSummary(
        date="2026-02-12",
        stocks=sample_stocks,
        total_screened=150,
    )


@pytest.fixture
def empty_summary():
    """Empty screening summary for testing."""
    return ScreeningSummary(
        date="2026-02-12",
        stocks=[],
        total_screened=0,
    )


# --- Morning Screening Tests ---

class TestMorningScreening:
    def test_format_basic(self, sample_summary):
        """Standard format should produce valid tweet."""
        tweet = format_morning_screening(
            sample_summary,
            "https://note.com/note_shi_toya/n/nfec0d30a4fcf",
        )
        assert len(tweet) <= 280, f"Tweet too long: {len(tweet)} chars"
        assert "注目銘柄" in tweet
        assert "2/12" in tweet
        assert "トヨタ" in tweet

    def test_format_empty(self, empty_summary):
        """Should handle empty results gracefully."""
        tweet = format_morning_screening(
            empty_summary,
            "https://note.com/note_shi_toya/n/nfec0d30a4fcf",
        )
        assert len(tweet) <= 280
        assert "条件を満たす銘柄がありませんでした" in tweet

    def test_compact_format(self, sample_summary):
        """Compact format should be shorter."""
        tweet = format_morning_screening_compact(
            sample_summary,
            "https://note.com/note_shi_toya/n/nfec0d30a4fcf",
        )
        assert len(tweet) <= 280, f"Compact tweet too long: {len(tweet)} chars"

    def test_format_date(self):
        """Date formatting should work correctly."""
        assert _format_date("2026-02-12") == "2/12"
        assert _format_date("2026-01-05") == "1/5"
        assert _format_date("invalid") == "invalid"

    def test_note_url_included(self, sample_summary):
        """Note URL should be in the tweet."""
        url = "https://note.com/note_shi_toya/n/nfec0d30a4fcf"
        tweet = format_morning_screening(sample_summary, url)
        assert url in tweet

    def test_code_without_suffix(self, sample_summary):
        """Stock codes should not have .T suffix."""
        tweet = format_morning_screening(
            sample_summary,
            "https://note.com/test",
        )
        assert ".T" not in tweet
        assert "7203" in tweet


# --- Note Promotion Tests ---

class TestNotePromotion:
    def test_all_variants_under_280(self):
        """All promotion variants should be ≤280 chars."""
        for i in range(5):
            tweet = get_promotion_tweet(variant=i)
            assert len(tweet) <= 280, (
                f"Variant {i} too long: {len(tweet)} chars\n{tweet}"
            )

    def test_contains_note_url(self):
        """All variants should contain a note URL."""
        for i in range(5):
            tweet = get_promotion_tweet(variant=i)
            assert "note.com/note_shi_toya" in tweet

    def test_specific_variant(self):
        """Specific variant should be deterministic."""
        tweet1 = get_promotion_tweet(variant=0)
        tweet2 = get_promotion_tweet(variant=0)
        assert tweet1 == tweet2

    def test_different_variants(self):
        """Different variants should produce different tweets."""
        tweets = {get_promotion_tweet(variant=i) for i in range(5)}
        assert len(tweets) == 5, "All variants should be unique"


# --- Alert Tests ---

class TestAlert:
    def test_volume_spike(self, sample_stocks):
        """Volume spike alert should be valid."""
        tweet = format_alert_tweet(
            sample_stocks[0],
            alert_type="volume_spike",
            note_url="https://note.com/test",
        )
        assert len(tweet) <= 280
        assert "出来高急増" in tweet
        assert "7203" in tweet

    def test_price_surge(self, sample_stocks):
        """Price surge alert should be valid."""
        tweet = format_alert_tweet(
            sample_stocks[0],
            alert_type="price_surge",
        )
        assert "急騰" in tweet
