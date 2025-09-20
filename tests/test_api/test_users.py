"""Test user endpoints."""

import pytest
from fastapi import status
from fastapi.testclient import TestClient


def test_create_user(client: TestClient, sample_user):
    """Test user creation."""
    response = client.post("/api/v1/users", json=sample_user)
    assert response.status_code == status.HTTP_201_CREATED

    data = response.json()
    assert data["status"] == "success"
    assert data["message"] == "User created successfully"
    assert data["data"]["email"] == sample_user["email"]
    assert data["data"]["name"] == sample_user["name"]
    assert data["data"]["is_active"] == sample_user["is_active"]
    assert "id" in data["data"]
    assert "created_at" in data["data"]
    assert "updated_at" in data["data"]


def test_create_user_duplicate_email(client: TestClient, sample_user):
    """Test creating user with duplicate email fails."""
    # Create first user
    response = client.post("/api/v1/users", json=sample_user)
    assert response.status_code == status.HTTP_201_CREATED

    # Try to create user with same email
    response = client.post("/api/v1/users", json=sample_user)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

    data = response.json()
    assert data["error"] == "HTTPException"
    assert "already exists" in data["message"]


def test_get_user(client: TestClient, sample_user):
    """Test getting user by ID."""
    # Create user first
    create_response = client.post("/api/v1/users", json=sample_user)
    created_user = create_response.json()["data"]
    user_id = created_user["id"]

    # Get the user
    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["status"] == "success"
    assert data["message"] == "User retrieved successfully"
    assert data["data"]["id"] == user_id
    assert data["data"]["email"] == sample_user["email"]


def test_get_nonexistent_user(client: TestClient):
    """Test getting nonexistent user returns 404."""
    response = client.get("/api/v1/users/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND

    data = response.json()
    assert data["error"] == "HTTPException"
    assert data["message"] == "User not found"


def test_list_users(client: TestClient, sample_user):
    """Test listing users."""
    # Create a user first
    client.post("/api/v1/users", json=sample_user)

    # List users
    response = client.get("/api/v1/users")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["status"] == "success"
    assert "Retrieved" in data["message"]
    assert isinstance(data["data"], list)
    assert len(data["data"]) >= 1


def test_delete_user(client: TestClient, sample_user):
    """Test deleting user."""
    # Create user first
    create_response = client.post("/api/v1/users", json=sample_user)
    created_user = create_response.json()["data"]
    user_id = created_user["id"]

    # Delete the user
    response = client.delete(f"/api/v1/users/{user_id}")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["status"] == "success"
    assert data["message"] == "User deleted successfully"
    assert data["data"] is None

    # Verify user is deleted
    get_response = client.get(f"/api/v1/users/{user_id}")
    assert get_response.status_code == status.HTTP_404_NOT_FOUND


def test_delete_nonexistent_user(client: TestClient):
    """Test deleting nonexistent user returns 404."""
    response = client.delete("/api/v1/users/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND

    data = response.json()
    assert data["error"] == "HTTPException"
    assert data["message"] == "User not found"


def test_create_user_invalid_data(client: TestClient):
    """Test creating user with invalid data."""
    invalid_user = {
        "name": "Test User",
        # Missing required email field
    }

    response = client.post("/api/v1/users", json=invalid_user)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_create_user_short_password(client: TestClient):
    """Test creating user with short password."""
    user_with_short_password = {
        "email": "test@example.com",
        "name": "Test User",
        "password": "short",  # Too short
        "is_active": True,
    }

    response = client.post("/api/v1/users", json=user_with_short_password)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
