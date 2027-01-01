"""Products resource for Malipopay API."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote

from ..filters import with_skip


class Products:
    """Manage products: create, list, get, update."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def create(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.post("/api/v1/product", params)

    def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/product", with_skip(params))

    def get(self, id: str) -> Any:
        return self._http.get(f"/api/v1/product/{quote(id, safe='')}")

    def get_by_number(self, product_no: str) -> Any:
        return self._http.get(f"/api/v1/product/product/{quote(product_no, safe='')}")

    def update(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.put("/api/v1/product", params)


class AsyncProducts:
    """Async products resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def create(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.post("/api/v1/product", params)

    async def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/product", with_skip(params))

    async def get(self, id: str) -> Any:
        return await self._http.get(f"/api/v1/product/{quote(id, safe='')}")

    async def get_by_number(self, product_no: str) -> Any:
        return await self._http.get(f"/api/v1/product/product/{quote(product_no, safe='')}")

    async def update(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.put("/api/v1/product", params)
