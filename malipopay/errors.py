"""Malipopay error classes for API error handling."""

from typing import Optional, Dict


class MalipopayError(Exception):
    """Base error for all Malipopay SDK errors."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        code: Optional[int] = None,
        details: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r}, status_code={self.status_code})"


class AuthenticationError(MalipopayError):
    """Raised when the API key is invalid or missing (HTTP 401)."""

    def __init__(self, message: str = "Invalid API key") -> None:
        super().__init__(message, status_code=401)


class PermissionError(MalipopayError):
    """Raised when the API key lacks required permissions (HTTP 403)."""

    def __init__(self, message: str = "Insufficient permissions") -> None:
        super().__init__(message, status_code=403)


class NotFoundError(MalipopayError):
    """Raised when the requested resource does not exist (HTTP 404)."""

    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message, status_code=404)


class ValidationError(MalipopayError):
    """Raised when request parameters fail validation (HTTP 422)."""

    def __init__(
        self,
        message: str,
        fields: Optional[Dict[str, str]] = None,
    ) -> None:
        super().__init__(message, status_code=422)
        self.fields = fields


class RateLimitError(MalipopayError):
    """Raised when the API rate limit is exceeded (HTTP 429)."""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: Optional[int] = None,
    ) -> None:
        super().__init__(message, status_code=429)
        self.retry_after = retry_after


class ApiError(MalipopayError):
    """Raised for server-side errors (HTTP 5xx and other unexpected statuses)."""

    def __init__(
        self,
        message: str,
        status_code: int,
        code: Optional[int] = None,
    ) -> None:
        super().__init__(message, status_code=status_code, code=code)


class ConnectionError(MalipopayError):
    """Raised when the SDK cannot reach the Malipopay API."""

    def __init__(self, message: str = "Connection failed") -> None:
        super().__init__(message)
