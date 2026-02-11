"""Morning screening result tweet templates."""
from src.data_reader import ScreeningSummary, ScreeningStock


# Medal emojis for top 3
MEDALS = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]

# Signal emoji mapping
SIGNAL_EMOJI = {
    "strong_buy": "🔥",
    "buy": "📈",
    "hold": "➡️",
    "sell": "📉",
    "strong_sell": "⚠️",
}


def _format_score_bar(score: float) -> str:
    """Create a visual score indicator."""
    if score >= 80:
        return "🟢"
    elif score >= 70:
        return "🔵"
    elif score >= 60:
        return "🟡"
    else:
        return "⚪"


def _format_stock_line(rank: int, stock: ScreeningStock) -> str:
    """Format a single stock line for the tweet."""
    medal = MEDALS[rank] if rank < len(MEDALS) else f"{rank+1}."

    # Clean code: remove .T suffix for readability
    code = stock.code.replace(".T", "")

    # Score indicator
    score_icon = _format_score_bar(stock.score)

    # Extract key reasons (keep it short)
    reasons_short = ""
    if stock.reasons:
        # Take first 2 reasons if available
        reason_list = [r.strip() for r in stock.reasons.split(",")]
        reasons_short = " ".join(reason_list[:2])

    line = f"{medal} {code} {stock.name}\n"
    line += f"   {score_icon} {stock.score:.0f}点"
    if reasons_short:
        line += f" ▸ {reasons_short}"

    return line


def format_morning_screening(
    summary: ScreeningSummary,
    note_url: str,
) -> str:
    """
    Format the morning screening results for X post.

    Args:
        summary: Screening results.
        note_url: Note article URL to promote.

    Returns:
        Formatted tweet text (≤280 chars).
    """
    if not summary.stocks:
        return (
            f"📊 本日のスクリーニング（{_format_date(summary.date)}）\n\n"
            "本日は条件を満たす銘柄がありませんでした。\n\n"
            f"🔮 予想モデルの詳細👇\n{note_url}\n\n"
            "#日本株 #株式投資"
        )

    # Header
    date_str = _format_date(summary.date)
    lines = [f"📊 本日の注目銘柄（{date_str}）\n"]

    # Stock lines (limit to fit 280 chars)
    for i, stock in enumerate(summary.stocks[:3]):
        lines.append(_format_stock_line(i, stock))

    # Footer with note link
    lines.append(f"\n🔮 詳細はこちら👇\n{note_url}")
    lines.append("\n#日本株 #株式投資 #スクリーニング")

    tweet = "\n".join(lines)

    # If too long, trim to fit
    if len(tweet) > 280:
        tweet = _trim_to_fit(summary, note_url)

    return tweet


def format_morning_screening_compact(
    summary: ScreeningSummary,
    note_url: str,
) -> str:
    """
    Ultra-compact version for when the standard format is too long.

    Args:
        summary: Screening results.
        note_url: Note article URL.

    Returns:
        Compact tweet text (≤280 chars).
    """
    if not summary.stocks:
        return (
            f"📊 スクリーニング結果（{_format_date(summary.date)}）\n"
            "条件該当なし\n\n"
            f"🔮 {note_url}\n"
            "#日本株 #株式投資"
        )

    date_str = _format_date(summary.date)
    lines = [f"📊 注目銘柄（{date_str}）\n"]

    for i, stock in enumerate(summary.stocks[:3]):
        code = stock.code.replace(".T", "")
        icon = _format_score_bar(stock.score)
        lines.append(f"{MEDALS[i]} {code} {stock.name} {icon}{stock.score:.0f}")

    lines.append(f"\n🔮 {note_url}")
    lines.append("#日本株 #株式投資")

    return "\n".join(lines)


def _trim_to_fit(
    summary: ScreeningSummary,
    note_url: str,
) -> str:
    """Progressively trim content to fit 280 chars."""
    # Try with 3 stocks, compact format
    tweet = format_morning_screening_compact(summary, note_url)
    if len(tweet) <= 280:
        return tweet

    # Try with 2 stocks
    summary_2 = ScreeningSummary(
        date=summary.date,
        stocks=summary.stocks[:2],
        total_screened=summary.total_screened,
    )
    tweet = format_morning_screening_compact(summary_2, note_url)
    if len(tweet) <= 280:
        return tweet

    # Absolute minimal
    stock = summary.stocks[0]
    code = stock.code.replace(".T", "")
    return (
        f"📊 本日の注目（{_format_date(summary.date)}）\n"
        f"🥇 {code} {stock.name} ({stock.score:.0f}点)\n\n"
        f"🔮 {note_url}\n"
        "#日本株 #株式投資"
    )


def _format_date(date_str: str) -> str:
    """Format date string for display (YYYY-MM-DD -> M/D)."""
    try:
        parts = date_str.split("-")
        return f"{int(parts[1])}/{int(parts[2])}"
    except (IndexError, ValueError):
        return date_str
