"""MaliPoPay Python SDK - Official Python library for the MaliPoPay payment platform."""

from .client import AsyncMaliPoPay, MaliPoPay
from .errors import (
    ApiError,
    AuthenticationError,
    ConnectionError,
    MaliPoPayError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    ValidationError,
)
from .webhooks import Webhooks

__all__ = [
    # Clients
    "MaliPoPay",
    "AsyncMaliPoPay",
    # Webhooks
    "Webhooks",
    # Errors
    "MaliPoPayError",
    "AuthenticationError",
    "PermissionError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "ApiError",
    "ConnectionError",
]

__version__ = "1.0.0"
