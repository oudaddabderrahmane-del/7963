from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.status import *

class APIError(Exception):
    def __init__(self, status_code: int, message: str, error_code: str | None = None, details: dict | None = None):
        self.status_code = status_code
        self.message = message
        self.error_code = error_code
        self.details = details or {}

class ValidationError(APIError):
    def __init__(self, message: str = "Validation failed", details: dict | None = None):
        super().__init__(400, message, "VALIDATION_ERROR", details)

class AuthError(APIError):
    def __init__(self, message: str = "Authentication required"):
        super().__init__(401, message, "AUTH_ERROR")

class ForbiddenError(APIError):
    def __init__(self, message: str = "Access denied"):
        super().__init__(403, message, "FORBIDDEN")

class NotFoundError(APIError):
    def __init__(self, resource: str = "Resource"):
        super().__init__(404, f"{resource} not found", "NOT_FOUND")

class RateLimitError(APIError):
    def __init__(self, retry_after: int = 60):
        super().__init__(429, "Rate limit exceeded", "RATE_LIMIT", {"retry_after": retry_after})
