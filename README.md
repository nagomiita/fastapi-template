# FastAPI Template

## 概要

本プロジェクトは、AWS Lambda およびオンプレミサーバーでのデプロイメントをサポートする FastAPI テンプレートです。uv を用いたモダンな Python 環境管理と、コンテナベースのデプロイメント戦略を採用しています。

## 特徴

- **FastAPI**: 高性能で型安全な API フレームワーク
- **uv**: 高速な Python パッケージマネージャー
- **Lambda Web Adapter**: コード変更なしで Serverless デプロイ
- **デュアル対応**: AWS Lambda (Serverless) とオンプレミサー (Container) の両方をサポート
- **コンテナ化**: Docker を用いた一貫した実行環境
- **開発体験**: ホットリロード、自動ドキュメント生成、型検証

## システム要件

- Python 3.12+ (`.python-version`で指定)
- uv (Python パッケージマネージャー)
- Docker (オプション、本番環境推奨)
- AWS CLI (Lambda デプロイ時)

## セットアップ

### 1. uv のインストール

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. プロジェクトの初期化

```bash
# プロジェクトの作成（.python-versionファイルでバージョン指定済み）
uv sync

# 依存関係のインストール（新規プロジェクトの場合）
uv add fastapi uvicorn[standard] pydantic pydantic-settings
uv add --dev pytest pytest-asyncio httpx ruff mypy
```

### 3. Lambda 用依存関係の追加（Serverless デプロイ時）

```bash
# Lambda Web Adapter使用時は追加の依存関係は不要
# FastAPIアプリケーションをそのまま使用可能
```

## プロジェクト構成

```
fastapi-template/
├── .uv/                    # uv設定ディレクトリ
├── app/                    # FastAPIアプリケーション
│   ├── __init__.py
│   ├── main.py            # アプリケーションエントリポイント
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/        # APIエンドポイント（health, users）
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py      # 設定管理（環境検出、Lambda対応）
│   │   └── security.py    # セキュリティユーティリティ
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py     # Pydanticモデル（API仕様）
│   └── services/
│       ├── __init__.py
│       └── business.py    # ビジネスロジック
├── tests/                  # テストスイート
│   ├── __init__.py
│   ├── conftest.py        # テスト設定
│   ├── test_main.py       # アプリケーションテスト
│   └── test_api/          # APIテスト
├── deployment/             # デプロイメント設定
│   ├── lambda/            # AWS Lambda（Serverless）
│   │   ├── Dockerfile.lambda # Lambda Web Adapter対応
│   │   ├── template.yaml  # SAM テンプレート（API Gateway含む）
│   │   ├── AWS-SETUP.md   # IAM設定手順書
│   │   ├── iam-policy-deployment.json # デプロイ用IAMポリシー
│   │   └── iam-trust-policy.json # Lambda実行用信頼ポリシー
│   └── onpremise/         # オンプレミサー
│       └── Dockerfile     # 本番用マルチステージビルド
├── .vscode/              # VSCode設定
│   ├── settings.json      # エディター・Python・ruff設定
│   ├── launch.json        # デバッグ設定
│   ├── tasks.json         # タスク設定
│   ├── extensions.json    # 推奨拡張機能
│   └── snippets.code-snippets # コードスニペット
├── pyproject.toml         # uv設定、依存関係、ツール設定
├── .python-version       # Pythonバージョン指定
├── ruff.toml             # フォーマット・リンター設定
├── docker-compose.yml     # 開発環境（DB・監視含む）
├── .env.example          # 環境変数テンプレート
├── .gitignore            # Git除外設定
└── README.md
```

## 開発

### ローカル開発サーバーの起動

```bash
# 開発サーバーの起動（ホットリロード有効）
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### コード品質チェック

```bash
# フォーマット（ruffで一本化）
uv run ruff format app/ tests/

# リンティング
uv run ruff check app/ tests/

# リンティング（自動修正）
uv run ruff check --fix app/ tests/

# 型チェック
uv run mypy app/
```

設定の詳細:
- [`ruff.toml`](ruff.toml) - フォーマット・リンター設定
- [`pyproject.toml`](pyproject.toml) - pytest・mypy・カバレッジ設定

### テスト実行

```bash
# 全テスト実行
uv run pytest

# カバレッジ付きテスト
uv run pytest --cov=app --cov-report=html
```

テストの詳細は以下を参照：
- [`tests/test_main.py`](tests/test_main.py) - アプリケーション全体のテスト
- [`tests/test_api/test_users.py`](tests/test_api/test_users.py) - ユーザーAPIのテスト
- [`tests/conftest.py`](tests/conftest.py) - テスト設定とフィクスチャ

## デプロイメント

### AWS Lambda (Serverless) - Lambda Web Adapter 使用

#### 前提条件

```bash
# AWS CLI、SAM CLI、Dockerのインストールが必要
pip install aws-sam-cli
# または uvでインストール
uv tool install aws-sam-cli
```

**IAM権限設定:**
- AWS IAMユーザー作成とポリシー設定が必要
- 詳細な手順は [`deployment/lambda/AWS-SETUP.md`](deployment/lambda/AWS-SETUP.md) を参照
- 必要なポリシー: [`deployment/lambda/iam-policy-deployment.json`](deployment/lambda/iam-policy-deployment.json)

#### Dockerfile.lambda の設定

Lambda Web Adapter対応のDockerfileは [`deployment/lambda/Dockerfile.lambda`](deployment/lambda/Dockerfile.lambda) を参照してください。

#### SAM テンプレート (template.yaml)

詳細なSAM設定（HTTP API・REST API両対応、CloudWatch設定、IAMロール等）は [`deployment/lambda/template.yaml`](deployment/lambda/template.yaml) を参照してください。

#### デプロイ手順

```bash
# SAMを使用したビルドとデプロイ
cd deployment/lambda/
sam build
sam deploy --guided

# 初回デプロイ後は以下で更新可能
sam deploy
```

#### ローカルテスト

```bash
# SAMローカル実行
sam local start-api

# Dockerイメージでのローカルテスト
docker build -f deployment/lambda/Dockerfile.lambda -t fastapi-lambda .
docker run -d -p 8000:8000 fastapi-lambda
curl localhost:8000/
```

### オンプレミサー (Docker)

```bash
# プロダクションイメージのビルド
docker build -f deployment/onpremise/Dockerfile -t fastapi-app .

# コンテナの実行
docker run -d -p 8000:8000 --env-file .env fastapi-app

# Docker Composeでの実行
docker-compose up -d
```

詳細なDocker設定は以下を参照：
- [`deployment/onpremise/Dockerfile`](deployment/onpremise/Dockerfile) - 本番用マルチステージビルド
- [`docker-compose.yml`](docker-compose.yml) - 開発環境（PostgreSQL・Redis・監視ツール含む）

### Kubernetes (オンプレミサー)

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fastapi-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fastapi-app
  template:
    metadata:
      labels:
        app: fastapi-app
    spec:
      containers:
        - name: fastapi-app
          image: fastapi-app:latest
          ports:
            - containerPort: 8000
          env:
            - name: ENV
              value: "production"
```

## 設定管理

### 環境変数

```bash
# .env ファイルの作成
cp .env.example .env
```

環境変数の詳細な説明と設定例は [`.env.example`](.env.example) を参照してください。

主要な環境変数:
- `ENV`: 実行環境 (development, staging, production)
- `DEBUG`: デバッグモード (true/false)
- `API_PREFIX`: API プレフィックス (/api/v1)
- `DATABASE_URL`: データベース接続 URL
- `AWS_REGION`: AWS リージョン (Lambda 使用時)

### 環境別設定

設定クラスの詳細な実装は [`app/core/config.py`](app/core/config.py) を参照してください。環境検出、Lambda対応、ドキュメントURL制御等の機能が含まれています。

## API 仕様

### エンドポイント

- `GET /`: ヘルスチェック
- `GET /docs`: Swagger UI (開発環境のみ)
- `GET /redoc`: ReDoc (開発環境のみ)
- `GET /api/v1/health`: アプリケーションヘルスチェック

### API Gateway ルーティング

#### HTTP API (推奨)

- **エンドポイント**: `https://{api-id}.execute-api.{region}.amazonaws.com/`
- **特徴**: 低レイテンシ、低コスト、HTTP/2 対応
- **用途**: 一般的な REST API

#### REST API (従来型)

- **エンドポイント**: `https://{api-id}.execute-api.{region}.amazonaws.com/Prod/`
- **特徴**: 高機能、カスタマイズ性が高い
- **用途**: カスタムドメイン、WAF、詳細な認証が必要な場合

#### ルーティング設定

```yaml
# すべてのパスをFastAPIに委譲
Path: /{proxy+}    # /api/v1/users など
Path: /            # ルートパス
Method: ANY        # すべてのHTTPメソッド
```

### レスポンス形式

```json
{
  "status": "success",
  "data": {},
  "message": "Success",
  "timestamp": "2025-01-15T10:30:00Z"
}
```

### API Gateway 設定例

FastAPIアプリケーションの詳細な設定（root_path、CORS、例外ハンドラー等）は [`app/main.py`](app/main.py) を参照してください。

## パフォーマンス考慮事項

### FastAPI 最適化

- **非同期処理**: I/O バウンドなタスクでの async/await 活用
- **Pydantic 設定**: バリデーション最適化
- **依存性注入**: 効率的なリソース管理

### Lambda 最適化

- **コールドスタート削減**: プロビジョニング済み同時実行数の設定
- **メモリ設定**: CPU パフォーマンスとコストバランス
- **パッケージサイズ**: 必要最小限の依存関係

### オンプレミサー最適化

- **マルチワーカー**: Gunicorn + Uvicorn workers
- **リソース制限**: Docker/Kubernetes でのリソース制約
- **ヘルスチェック**: Kubernetes livenessProbe/readinessProbe

## セキュリティ

- **入力検証**: Pydantic モデルによる型安全な検証
- **CORS 設定**: 本番環境での適切なオリジン制限
- **認証・認可**: JWT/OAuth2 サポート
- **シークレット管理**: AWS Secrets Manager/環境変数

## モニタリング

### ログ

ログ設定とロガーの使用例は [`app/main.py`](app/main.py) および [`app/services/business.py`](app/services/business.py) を参照してください。

### メトリクス

- **Lambda**: CloudWatch メトリクス
- **オンプレミサー**: Prometheus + Grafana

## トラブルシューティング

### よくある問題

1. **依存関係の競合**

   ```bash
   uv lock --upgrade  # 依存関係の再解決
   ```

2. **Lambda パッケージサイズ超過**

   - 不要な依存関係の削除
   - Lambda Web Adapter を使用したコンテナイメージ最適化

3. **コールドスタート問題**
   - プロビジョニング済み同時実行数の設定
   - Lambda Web Adapter による起動時間の最適化

## ライセンス

MIT License

## 貢献

1. Fork
2. Feature branch 作成 (`git checkout -b feature/amazing-feature`)
3. Commit (`git commit -m 'Add amazing feature'`)
4. Push (`git push origin feature/amazing-feature`)
5. Pull Request 作成

## 参考資料

- [FastAPI 公式ドキュメント](https://fastapi.tiangolo.com/)
- [uv 公式ドキュメント](https://docs.astral.sh/uv/)
- [AWS Lambda コンテナイメージ](https://docs.aws.amazon.com/lambda/latest/dg/images-create.html)
- [AWS Lambda Web Adapter](https://github.com/awslabs/aws-lambda-web-adapter)
