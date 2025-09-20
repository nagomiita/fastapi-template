"""User management endpoints."""

from typing import Any

from fastapi import APIRouter, HTTPException, status

from app.models.schemas import StandardResponse, UserCreate, UserResponse

router = APIRouter()

# Mock user database (replace with real database in production)
fake_users_db: dict[int, dict[str, Any]] = {}
next_user_id = 1


@router.post(
    "/users",
    response_model=StandardResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_user(user: UserCreate) -> StandardResponse[UserResponse]:
    """Create a new user.

    Args:
        user: User creation data

    Returns:
        Created user data

    Raises:
        HTTPException: If user with email already exists
    """
    global next_user_id

    # Check if user with email already exists
    for existing_user in fake_users_db.values():
        if existing_user["email"] == user.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists",
            )

    # Create new user
    user_data = {
        "id": next_user_id,
        "email": user.email,
        "name": user.name,
        "is_active": user.is_active,
        "created_at": "2025-01-15T10:30:00Z",
        "updated_at": "2025-01-15T10:30:00Z",
    }

    fake_users_db[next_user_id] = user_data
    next_user_id += 1

    return StandardResponse(
        status="success",
        data=UserResponse(**user_data),
        message="User created successfully",
    )


@router.get("/users/{user_id}", response_model=StandardResponse[UserResponse])
async def get_user(user_id: int) -> StandardResponse[UserResponse]:
    """Get user by ID.

    Args:
        user_id: User ID

    Returns:
        User data

    Raises:
        HTTPException: If user not found
    """
    if user_id not in fake_users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    user_data = fake_users_db[user_id]
    return StandardResponse(
        status="success",
        data=UserResponse(**user_data),
        message="User retrieved successfully",
    )


@router.get("/users", response_model=StandardResponse[list[UserResponse]])
async def list_users() -> StandardResponse[list[UserResponse]]:
    """List all users.

    Returns:
        List of users
    """
    users = [UserResponse(**user_data) for user_data in fake_users_db.values()]

    return StandardResponse(
        status="success",
        data=users,
        message=f"Retrieved {len(users)} users",
    )


@router.delete("/users/{user_id}", response_model=StandardResponse[None])
async def delete_user(user_id: int) -> StandardResponse[None]:
    """Delete user by ID.

    Args:
        user_id: User ID

    Returns:
        Success message

    Raises:
        HTTPException: If user not found
    """
    if user_id not in fake_users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    del fake_users_db[user_id]

    return StandardResponse(
        status="success",
        data=None,
        message="User deleted successfully",
    )
