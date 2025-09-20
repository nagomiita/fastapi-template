"""Business logic services."""

import logging
from typing import Any

logger = logging.getLogger(__name__)


class UserService:
    """User business logic service."""

    def __init__(self) -> None:
        """Initialize the user service."""
        pass

    async def validate_user_data(self, user_data: dict[str, Any]) -> bool:
        """Validate user data.

        Args:
            user_data: User data to validate

        Returns:
            True if valid, False otherwise
        """
        required_fields = ["email", "name"]
        for field in required_fields:
            if field not in user_data or not user_data[field]:
                logger.warning("Missing required field: %s", field)
                return False

        # Validate email format (basic validation)
        email = user_data["email"]
        if "@" not in email or "." not in email:
            logger.warning("Invalid email format: %s", email)
            return False

        return True

    async def process_user_creation(self, user_data: dict[str, Any]) -> dict[str, Any]:
        """Process user creation with business logic.

        Args:
            user_data: User data

        Returns:
            Processed user data
        """
        logger.info("Processing user creation for: %s", user_data.get("email"))

        # Add business logic here
        processed_data = user_data.copy()

        # Example: normalize email
        if "email" in processed_data:
            processed_data["email"] = processed_data["email"].lower().strip()

        # Example: capitalize name
        if "name" in processed_data:
            processed_data["name"] = processed_data["name"].strip().title()

        return processed_data


class NotificationService:
    """Notification service for sending emails, SMS, etc."""

    def __init__(self) -> None:
        """Initialize the notification service."""
        pass

    async def send_welcome_email(self, email: str, name: str) -> bool:
        """Send welcome email to new user.

        Args:
            email: User email
            name: User name

        Returns:
            True if sent successfully
        """
        logger.info("Sending welcome email to: %s", email)

        # In a real application, you would integrate with email service
        # like AWS SES, SendGrid, etc.
        logger.info("Welcome email sent successfully to %s", name)
        return True

    async def send_notification(self, user_id: int, message: str) -> bool:
        """Send notification to user.

        Args:
            user_id: User ID
            message: Notification message

        Returns:
            True if sent successfully
        """
        logger.info("Sending notification to user %d: %s", user_id, message)

        # Mock notification sending
        return True


# Service instances
user_service = UserService()
notification_service = NotificationService()
