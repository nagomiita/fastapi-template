"""Application settings and configuration."""

import os
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application settings
    app_name: str = Field(default="FastAPI Template", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    env: Literal["development", "staging", "production"] = Field(
        default="development", description="Environment"
    )

    # API settings
    api_prefix: str = Field(default="/api/v1", description="API prefix")
    docs_url: str | None = Field(default="/docs", description="Swagger UI URL")
    redoc_url: str | None = Field(default="/redoc", description="ReDoc URL")
    openapi_url: str | None = Field(
        default="/openapi.json", description="OpenAPI JSON URL"
    )

    # Server settings
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")

    # AWS settings (for Lambda deployment)
    aws_region: str | None = Field(default=None, description="AWS region")
    aws_account_id: str | None = Field(default=None, description="AWS account ID")

    # Security settings
    secret_key: str = Field(
        default="your-secret-key-here-change-in-production",
        description="Secret key for JWT token signing",
    )
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(
        default=30, description="Access token expiration time in minutes"
    )

    # CORS settings
    backend_cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        description="Allowed CORS origins",
    )

    # Logging settings
    log_level: str = Field(default="INFO", description="Log level")
    log_format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log format",
    )

    @property
    def is_development(self) -> bool:
        """Check if the environment is development."""
        return self.env == "development"

    @property
    def is_production(self) -> bool:
        """Check if the environment is production."""
        return self.env == "production"

    @property
    def is_lambda(self) -> bool:
        """Check if running in AWS Lambda."""
        return bool(os.getenv("AWS_LAMBDA_FUNCTION_NAME"))

    @property
    def root_path(self) -> str:
        """Get root path for API Gateway integration."""
        if self.is_lambda and self.is_production:
            return "/Prod"
        return ""

    def setup_docs_urls(self) -> dict[str, str | None]:
        """Configure documentation URLs based on environment."""
        if self.is_production:
            return {
                "docs_url": None,
                "redoc_url": None,
                "openapi_url": None,
            }
        return {
            "docs_url": self.docs_url,
            "redoc_url": self.redoc_url,
            "openapi_url": self.openapi_url,
        }


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
