"""
Utility functions for the application.
"""

import re
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_username(username: str) -> bool:
    """Validate username format."""
    if len(username) < 3 or len(username) > 50:
        return False
    pattern = r'^[a-zA-Z0-9_-]+$'
    return bool(re.match(pattern, username))


def validate_password(password: str) -> bool:
    """Validate password strength."""
    if len(password) < 8:
        return False
    
    has_uppercase = any(c.isupper() for c in password)
    has_lowercase = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
    
    return has_uppercase and has_lowercase and has_digit and has_special


def truncate_text(text: str, length: int = 100) -> str:
    """Truncate text to specified length."""
    if len(text) <= length:
        return text
    return text[:length-3] + "..."


def format_error_message(error: Exception) -> dict:
    """Format error message for API response."""
    return {
        "error": str(error),
        "type": type(error).__name__
    }


def paginate_query(skip: int = 0, limit: int = 10) -> tuple:
    """Validate and return pagination parameters."""
    if skip < 0:
        skip = 0
    if limit < 1 or limit > 100:
        limit = 10
    return skip, limit


async def log_user_action(user_id: int, action: str, details: Optional[dict] = None):
    """Log user actions for audit trail."""
    message = f"User {user_id} performed action: {action}"
    if details:
        message += f" - Details: {details}"
    logger.info(message)
