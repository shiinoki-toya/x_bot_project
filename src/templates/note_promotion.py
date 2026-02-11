"""Note promotion tweet templates."""
import random
from datetime import datetime


# Note URLs
NOTE_JA = "https://note.com/note_shi_toya/n/nfec0d30a4fcf"
NOTE_EN = "https://note.com/note_shi_toya/n/n1cd8ed799200"


def get_promotion_tweet(variant: int | None = None) -> str:
    """
    Get a note promotion tweet. Multiple variants for rotation.

    Args:
        variant: Specific variant number (0-based). None = random.

    Returns:
        Promotion tweet text (≤280 chars).
    """
    templates = [
        _variant_system_overview,
        _variant_performance,
        _variant_tech_stack,
        _variant_english,
        _variant_why_ml,
    ]

    if variant is None:
        variant = _get_daily_variant(len(templates))

    idx = variant % len(templates)
    return templates[idx]()


def _get_daily_variant(num_variants: int) -> int:
    """Get a deterministic variant based on today's date."""
    today = datetime.now()
    return (today.year * 1000 + today.timetuple().tm_yday) % num_variants


def _variant_system_overview() -> str:
    """System overview promotion."""
    return (
        "📝 東証全銘柄を毎朝5秒でスクリーニング\n\n"
        "✅ テクニカル分析 + LightGBM\n"
        "✅ バックテスト勝率 77.5%\n"
        "✅ シャープレシオ 1.19\n"
        "✅ 毎朝自動でDiscordに配信\n\n"
        "132倍高速化の裏側を公開中👇\n"
        f"{NOTE_JA}\n\n"
        "#株式投資 #機械学習 #Python #個人開発"
    )


def _variant_performance() -> str:
    """Performance-focused promotion."""
    return (
        "🔮 MLで株価予測してみた結果\n\n"
        "📊 LightGBMでTop5銘柄を選定\n"
        "📈 勝率: 77.5%（ランダム: 25%）\n"
        "📉 シャープレシオ: 1.19\n\n"
        "テクニカル+ファンダメンタルの\n"
        "ハイブリッド分析の仕組みを解説👇\n"
        f"{NOTE_JA}\n\n"
        "#日本株 #株式投資 #データ分析"
    )


def _variant_tech_stack() -> str:
    """Tech stack promotion."""
    return (
        "🛠️ 株式スクリーニングBotの技術スタック\n\n"
        "🐍 Python + LightGBM\n"
        "📊 yfinance + テクニカル指標\n"
        "🤖 Discord Bot で毎朝配信\n"
        "⚡ 132倍の高速化を実現\n\n"
        "制作過程と実装の詳細👇\n"
        f"{NOTE_JA}\n\n"
        "#Python #機械学習 #個人開発"
    )


def _variant_english() -> str:
    """English version promotion."""
    return (
        "🌐 Built a 132x faster stock screener\n\n"
        "✅ Technical Analysis + LightGBM\n"
        "✅ 77.5% backtest win rate\n"
        "✅ Sharpe ratio 1.19\n"
        "✅ Auto-delivers picks via Discord\n\n"
        "Full write-up (English) 👇\n"
        f"{NOTE_EN}\n\n"
        "#buildinpublic #Python #ML #trading"
    )


def _variant_why_ml() -> str:
    """Why ML for stock screening."""
    return (
        "💡 なぜ機械学習でスクリーニング？\n\n"
        "• 人間のバイアスを排除\n"
        "• 数百の銘柄を同時評価\n"
        "• テクニカル×ファンダの複合判断\n"
        "• 毎朝5秒で完了\n\n"
        "ランダム選択の3倍の勝率を実現した\n"
        "仕組みを解説しています👇\n"
        f"{NOTE_JA}\n\n"
        "#株式投資 #AI #機械学習"
    )
