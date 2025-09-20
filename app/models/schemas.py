"""Pydantic models for request/response schemas."""

from datetime import datetime
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class StandardResponse(BaseModel, Generic[T]):
    """Standard API response format."""

    status: str = Field(description="Response status", examples=["success", "error"])
    data: T | None = Field(default=None, description="Response data")
    message: str = Field(description="Response message", examples=["Success"])
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(), description="Response timestamp"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "status": "success",
                    "data": {},
                    "message": "Success",
                    "timestamp": "2025-01-15T10:30:00Z",
                }
            ]
        }
    }


class HealthCheckResponse(BaseModel):
    """Health check response."""

    status: str = Field(description="Service status", examples=["healthy"])
    version: str = Field(description="Application version", examples=["1.0.0"])
    environment: str = Field(description="Environment", examples=["development"])
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(), description="Check timestamp"
    )
    checks: dict[str, Any] = Field(
        default_factory=dict, description="Additional health checks"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "status": "healthy",
                    "version": "1.0.0",
                    "environment": "development",
                    "timestamp": "2025-01-15T10:30:00Z",
                    "checks": {"database": "healthy", "redis": "healthy"},
                }
            ]
        }
    }


class ErrorResponse(BaseModel):
    """Error response format."""

    error: str = Field(description="Error type", examples=["ValidationError"])
    message: str = Field(description="Error message", examples=["Invalid input"])
    details: dict[str, Any] | None = Field(
        default=None, description="Additional error details"
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(), description="Error timestamp"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "error": "ValidationError",
                    "message": "Invalid input provided",
                    "details": {"field": "email", "issue": "Invalid email format"},
                    "timestamp": "2025-01-15T10:30:00Z",
                }
            ]
        }
    }


# User-related schemas
class UserBase(BaseModel):
    """Base user schema."""

    email: str = Field(description="User email", examples=["user@example.com"])
    name: str = Field(description="User name", examples=["John Doe"])
    is_active: bool = Field(default=True, description="User status")


class UserCreate(UserBase):
    """User creation schema."""

    password: str = Field(
        min_length=8, description="User password", examples=["securepassword123"]
    )


class UserUpdate(BaseModel):
    """User update schema."""

    name: str | None = Field(default=None, description="User name")
    email: str | None = Field(default=None, description="User email")
    is_active: bool | None = Field(default=None, description="User status")


class UserResponse(UserBase):
    """User response schema."""

    id: int = Field(description="User ID", examples=[1])
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")

    model_config = {"from_attributes": True}


# Token schemas
class Token(BaseModel):
    """Access token response."""

    access_token: str = Field(description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(description="Token expiration time in seconds")


class TokenData(BaseModel):
    """Token data for validation."""

    username: str | None = Field(default=None, description="Username from token")
