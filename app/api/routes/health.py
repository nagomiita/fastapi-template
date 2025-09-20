"""Health check endpoints."""

import os
from datetime import datetime

from fastapi import APIRouter

from app.core.config import settings
from app.models.schemas import HealthCheckResponse

router = APIRouter()


@router.get("/health", response_model=HealthCheckResponse)
async def health_check() -> HealthCheckResponse:
    """Health check endpoint.

    Returns:
        Health check response with system status
    """
    # Perform basic health checks
    checks = {
        "api": "healthy",
        "timestamp": datetime.now().isoformat(),
    }

    # Add Lambda-specific checks if running in Lambda
    if settings.is_lambda:
        checks.update(
            {
                "lambda_function": os.getenv("AWS_LAMBDA_FUNCTION_NAME", "unknown"),
                "lambda_version": os.getenv("AWS_LAMBDA_FUNCTION_VERSION", "unknown"),
                "aws_region": os.getenv("AWS_REGION", "unknown"),
            }
        )

    return HealthCheckResponse(
        status="healthy",
        version=settings.app_version,
        environment=settings.env,
        timestamp=datetime.now(),
        checks=checks,
    )
