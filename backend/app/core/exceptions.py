"""Custom application exceptions."""
from typing import Any, Dict, Optional


class APIException(Exception):
    """Base API exception."""

    def __init__(
        self,
        status_code: int,
        error_code: str,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(APIException):
    """Validation error exception."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=422,
            error_code="VALIDATION_ERROR",
            message=message,
            details=details,
        )


class UnauthorizedError(APIException):
    """Unauthorized error exception."""

    def __init__(self, message: str = "Unauthorized"):
        super().__init__(
            status_code=401,
            error_code="UNAUTHORIZED",
            message=message,
        )


class ForbiddenError(APIException):
    """Forbidden error exception."""

    def __init__(self, message: str = "Access forbidden"):
        super().__init__(
            status_code=403,
            error_code="FORBIDDEN",
            message=message,
        )


class NotFoundError(APIException):
    """Not found error exception."""

    def __init__(self, resource: str, resource_id: Any = None):
        message = f"{resource} not found"
        if resource_id:
            message += f" with ID: {resource_id}"
        super().__init__(
            status_code=404,
            error_code="NOT_FOUND",
            message=message,
        )


class ConflictError(APIException):
    """Conflict error exception."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=409,
            error_code="CONFLICT",
            message=message,
            details=details,
        )


class InternalServerError(APIException):
    """Internal server error exception."""

    def __init__(self, message: str = "Internal server error"):
        super().__init__(
            status_code=500,
            error_code="INTERNAL_SERVER_ERROR",
            message=message,
        )
