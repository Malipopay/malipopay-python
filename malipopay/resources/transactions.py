"""Transactions resource for Malipopay API."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote

from ..filters import with_dates, with_skip


class Transactions:
    """Query transactions, search, paginate, and view tariffs."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/transactions", params)

    def get(self, id: str) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get(f"/api/v1/transactions/{quote(id, safe='')}")

    def search(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/transactions/search", with_skip(params))

    def paginate(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/transactions/pagination", with_dates(params))

    def tariffs(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """The fee for ``amount``, ``provider``, ``category`` (C2B or B2C) and ``network`` (on or off)."""
        return self._http.get("/api/v1/transactions/tariffs", params)


class AsyncTransactions:
    """Async transactions resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/transactions", params)

    async def get(self, id: str) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get(f"/api/v1/transactions/{quote(id, safe='')}")

    async def search(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/transactions/search", with_skip(params))

    async def paginate(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/transactions/pagination", with_dates(params))

    async def tariffs(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """The fee for ``amount``, ``provider``, ``category`` (C2B or B2C) and ``network`` (on or off)."""
        return await self._http.get("/api/v1/transactions/tariffs", params)
