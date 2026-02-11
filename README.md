# X 株式情報 Bot

東証スクリーニング結果を自動投稿し、noteの株式予想モデル記事を布教するX (Twitter) Bot。

## 機能

- 📊 **朝のスクリーニング結果投稿** — stock-prediction のML予測Top銘柄を毎朝投稿
- 📝 **note布教** — 5パターンのテンプレートを日替わりローテーション
- ⚡ **アラート** — 出来高急増・急騰銘柄の通知
- 🔍 **ドライラン** — 実際に投稿せずプレビュー確認

## セットアップ

```bash
# 依存関係インストール
pip install -r requirements.txt

# 環境変数設定
cp .env.example .env
# .env を編集してX APIキーとDBパスを設定
```

## X API キーの取得

1. [X Developer Portal](https://developer.x.com/) でFreeプランに登録
2. App を作成し、APIキーを取得
3. `.env` に設定

## 使い方

```bash
# スクリーニング結果を投稿
python -m src.main screening

# ドライラン（投稿せずプレビュー）
python -m src.main screening --dry-run

# note布教ポスト
python -m src.main promote
python -m src.main promote --variant 0  # 特定バリエーション

# DB状態確認
python -m src.main status

# 全投稿タイプをプレビュー
python -m src.main dry-run
```

## プロジェクト構成

```
x_project/
├── src/
│   ├── main.py              # CLIエントリーポイント
│   ├── config.py             # 設定管理
│   ├── x_client.py           # X API連携
│   ├── data_reader.py        # stock-prediction DB読み取り
│   └── templates/            # 投稿テンプレート
│       ├── morning_screening.py
│       ├── note_promotion.py
│       └── alert.py
├── tests/
├── .env.example
├── requirements.txt
└── README.md
```

## データ連携

`stock-prediction` プロジェクトのSQLite DB (`stock.db`) からスクリーニング結果を読み取ります。
`STOCK_DB_PATH` 環境変数でDBのパスを指定してください。
