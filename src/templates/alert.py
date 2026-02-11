"""Alert tweet templates (volume spikes, unusual activity)."""
from src.data_reader import ScreeningStock


def format_alert_tweet(
    stock: ScreeningStock,
    alert_type: str = "volume_spike",
    note_url: str = "",
) -> str:
    """
    Format an alert tweet for unusual stock activity.

    Args:
        stock: Stock data.
        alert_type: Type of alert.
        note_url: Optional note URL.

    Returns:
        Alert tweet text (≤280 chars).
    """
    code = stock.code.replace(".T", "")

    if alert_type == "volume_spike":
        tweet = (
            f"⚡ 出来高急増アラート\n\n"
            f"📌 {code} {stock.name}\n"
            f"スコア: {stock.score:.0f}点\n"
        )
    elif alert_type == "price_surge":
        tweet = (
            f"🚀 急騰アラート\n\n"
            f"📌 {code} {stock.name}\n"
            f"スコア: {stock.score:.0f}点\n"
        )
    else:
        tweet = (
            f"📢 注目銘柄アラート\n\n"
            f"📌 {code} {stock.name}\n"
            f"スコア: {stock.score:.0f}点\n"
        )

    if stock.reasons:
        reasons = [r.strip() for r in stock.reasons.split(",")][:2]
        tweet += f"理由: {' / '.join(reasons)}\n"

    if note_url:
        tweet += f"\n🔮 詳細👇\n{note_url}\n"

    tweet += "\n#日本株 #株式投資"

    return tweet
