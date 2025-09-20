"""Test main application."""

import pytest
from fastapi import status
from fastapi.testclient import TestClient


def test_root_endpoint(client: TestClient):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["status"] == "success"
    assert data["message"] == "FastAPI Template is running"
    assert "data" in data
    assert "timestamp" in data


def test_health_check(client: TestClient):
    """Test health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "1.0.0"
    assert data["environment"] == "development"
    assert "timestamp" in data
    assert "checks" in data


def test_docs_available_in_development(client: TestClient):
    """Test that documentation is available in development."""
    response = client.get("/docs")
    assert response.status_code == status.HTTP_200_OK

    response = client.get("/redoc")
    assert response.status_code == status.HTTP_200_OK

    response = client.get("/openapi.json")
    assert response.status_code == status.HTTP_200_OK


def test_cors_headers(client: TestClient):
    """Test CORS headers are set."""
    response = client.options("/", headers={"Origin": "http://localhost:3000"})
    assert "access-control-allow-origin" in response.headers


def test_404_error_handling(client: TestClient):
    """Test 404 error handling."""
    response = client.get("/nonexistent")
    assert response.status_code == status.HTTP_404_NOT_FOUND

    data = response.json()
    assert data["error"] == "HTTPException"
    assert "message" in data
    assert "timestamp" in data
