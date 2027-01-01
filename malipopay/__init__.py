"""Malipopay Python SDK - Official Python library for the Malipopay payment platform."""

from .client import AsyncMalipopay, Malipopay
from .errors import (
    ApiError,
    AuthenticationError,
    ConnectionError,
    MalipopayError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    ValidationError,
)
from .webhooks import Webhooks

__all__ = [
    # Clients
    "Malipopay",
    "AsyncMalipopay",
    # Webhooks
    "Webhooks",
    # Errors
    "MalipopayError",
    "AuthenticationError",
    "PermissionError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "ApiError",
    "ConnectionError",
    # Backward-compatible aliases (deprecated)
    "MaliPoPay",
    "AsyncMaliPoPay",
    "MaliPoPayError",
]

__version__ = "1.2.0"

# Backward-compatible aliases (deprecated, remove in v2.0.0)
MaliPoPay = Malipopay  # deprecated
AsyncMaliPoPay = AsyncMalipopay  # deprecated
MaliPoPayError = MalipopayError  # deprecated
