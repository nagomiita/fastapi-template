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

- Python 3.12+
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
# プロジェクトの作成
uv init --python 3.12
cd fastapi-template

# 依存関係のインストール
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
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPIアプリケーション
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/        # APIルート
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py      # 設定管理
│   │   └── security.py    # セキュリティ設定
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py     # Pydanticモデル
│   └── services/
│       ├── __init__.py
│       └── business.py    # ビジネスロジック
├── tests/
│   ├── __init__.py
│   ├── test_main.py
│   └── test_api/
├── deployment/
│   ├── lambda/
│   │   ├── Dockerfile.lambda
│   │   └── template.yaml      # SAM テンプレート
│   └── onpremise/
│       └── Dockerfile
├── pyproject.toml         # uv設定とプロジェクト依存関係
├── ruff.toml             # ruff設定ファイル
├── docker-compose.yml     # ローカル開発環境
├── .env.example          # 環境変数テンプレート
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

### テスト実行

```bash
# 全テスト実行
uv run pytest

# カバレッジ付きテスト
uv run pytest --cov=app --cov-report=html
```

## デプロイメント

### AWS Lambda (Serverless) - Lambda Web Adapter 使用

#### 前提条件

```bash
# AWS CLI、SAM CLI、Dockerのインストールが必要
pip install aws-sam-cli
# または uvでインストール
uv tool install aws-sam-cli
```

#### Dockerfile.lambda の設定

```dockerfile
FROM public.ecr.aws/docker/library/python:3.12-slim
COPY --from=public.ecr.aws/awsguru/aws-lambda-adapter:0.9.1 /lambda-adapter /opt/extensions/lambda-adapter

ENV PORT=8000
WORKDIR /var/task

# 依存関係のインストール
COPY pyproject.toml uv.lock ./
RUN pip install uv && uv pip install --system --no-deps --requirement uv.lock

# アプリケーションのコピー
COPY app/ ./app/

# FastAPIアプリケーションの起動（コード変更不要）
CMD exec uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

#### SAM テンプレート (template.yaml)

```yaml
AWSTemplateFormatVersion: "2010-09-09"
Transform: AWS::Serverless-2016-10-31

Globals:
  Function:
    Timeout: 30
    MemorySize: 512
    Environment:
      Variables:
        ENV: production

Resources:
  # Lambda Function
  FastAPIFunction:
    Type: AWS::Serverless::Function
    Properties:
      PackageType: Image
      ImageConfig:
        Command:
          ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
      Events:
        # API Gateway HTTP API (推奨)
        HttpApiCatchAll:
          Type: HttpApi
          Properties:
            Path: /{proxy+}
            Method: ANY
        HttpApiRoot:
          Type: HttpApi
          Properties:
            Path: /
            Method: ANY
        # API Gateway REST API（従来型、カスタムドメイン等が必要な場合）
        RestApiCatchAll:
          Type: Api
          Properties:
            Path: /{proxy+}
            Method: ANY
        RestApiRoot:
          Type: Api
          Properties:
            Path: /
            Method: ANY
    Metadata:
      Dockerfile: deployment/lambda/Dockerfile.lambda
      DockerContext: .
      DockerTag: python3.12-v1

  # Lambda関数のログ保持期間設定
  FastAPIFunctionLogGroup:
    Type: AWS::Logs::LogGroup
    Properties:
      LogGroupName: !Sub "/aws/lambda/${FastAPIFunction}"
      RetentionInDays: 7

Outputs:
  # HTTP API エンドポイント（推奨）
  HttpApiEndpoint:
    Description: "HTTP API Gateway endpoint URL (推奨)"
    Value: !Sub "https://${ServerlessHttpApi}.execute-api.${AWS::Region}.amazonaws.com/"

  # REST API エンドポイント
  RestApiEndpoint:
    Description: "REST API Gateway endpoint URL"
    Value: !Sub "https://${ServerlessRestApi}.execute-api.${AWS::Region}.amazonaws.com/Prod/"

  # Lambda関数名
  FastAPIFunctionName:
    Description: "Lambda Function Name"
    Value: !Ref FastAPIFunction
```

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

主要な環境変数:

- `ENV`: 実行環境 (development, staging, production)
- `DEBUG`: デバッグモード (true/false)
- `API_PREFIX`: API プレフィックス (/api/v1)
- `DATABASE_URL`: データベース接続 URL
- `AWS_REGION`: AWS リージョン (Lambda 使用時)

### 環境別設定

```python
# app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "FastAPI Template"
    debug: bool = False
    api_prefix: str = "/api/v1"

    class Config:
        env_file = ".env"

settings = Settings()
```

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

```python
# app/main.py
from fastapi import FastAPI

app = FastAPI(
    title="FastAPI Template",
    description="Lambda + API Gateway対応FastAPI",
    version="1.0.0",
    # API Gateway使用時のパス設定
    root_path="/Prod" if os.getenv("ENV") == "production" else ""
)
```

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

```python
import logging

# 構造化ログ
logger = logging.getLogger(__name__)
logger.info("API request", extra={"endpoint": "/api/v1/users", "method": "GET"})
```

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
