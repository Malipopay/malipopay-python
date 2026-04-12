"""Transactions resource for MaliPoPay API."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote


class Transactions:
    """Query transactions, search, paginate, and view tariffs."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/transactions", params)

    def get(self, id: str) -> Any:
        return self._http.get(f"/api/v1/transactions/{quote(id, safe='')}")

    def search(self, params: Dict[str, Any]) -> Any:
        return self._http.get("/api/v1/transactions/search", params)

    def paginate(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/transactions/pagination", params)

    def tariffs(self) -> Any:
        return self._http.get("/api/v1/transactions/tariffs")


class AsyncTransactions:
    """Async transactions resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/transactions", params)

    async def get(self, id: str) -> Any:
        return await self._http.get(f"/api/v1/transactions/{quote(id, safe='')}")

    async def search(self, params: Dict[str, Any]) -> Any:
        return await self._http.get("/api/v1/transactions/search", params)

    async def paginate(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/transactions/pagination", params)

    async def tariffs(self) -> Any:
        return await self._http.get("/api/v1/transactions/tariffs")
