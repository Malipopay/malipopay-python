"""Customers resource for Malipopay API."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote

from ..filters import with_dates, with_skip


class Customers:
    """Manage customers: check a number, look a customer up."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def create(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.post("/api/v1/customer", params)

    def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/customer", with_skip(with_dates(params)))

    def get(self, id: str) -> Any:
        return self._http.get(f"/api/v1/customer/{quote(id, safe='')}")

    def get_by_number(self, customer_no: str) -> Any:
        return self._http.get(f"/api/v1/customer/number/{quote(customer_no, safe='')}")

    def get_by_phone(self, phone_number: str) -> Any:
        return self._http.get(f"/api/v1/customer/phoneNumber/{quote(phone_number, safe='')}")

    def search(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/customer/search", with_skip(with_dates(params)))

    def verify(self, phone_number: str) -> Any:
        return self._http.post("/api/v1/customer/verify", {"phoneNumber": phone_number})


class AsyncCustomers:
    """Async customers resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def create(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.post("/api/v1/customer", params)

    async def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/customer", with_skip(with_dates(params)))

    async def get(self, id: str) -> Any:
        return await self._http.get(f"/api/v1/customer/{quote(id, safe='')}")

    async def get_by_number(self, customer_no: str) -> Any:
        return await self._http.get(f"/api/v1/customer/number/{quote(customer_no, safe='')}")

    async def get_by_phone(self, phone_number: str) -> Any:
        return await self._http.get(f"/api/v1/customer/phoneNumber/{quote(phone_number, safe='')}")

    async def search(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/customer/search", with_skip(with_dates(params)))

    async def verify(self, phone_number: str) -> Any:
        return await self._http.post("/api/v1/customer/verify", {"phoneNumber": phone_number})
