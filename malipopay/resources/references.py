"""References resource for MaliPoPay API."""

from __future__ import annotations

from typing import Any


class References:
    """Access reference data: banks, currencies, countries, etc."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def banks(self) -> Any:
        return self._http.get("/api/v1/banks")

    def institutions(self) -> Any:
        return self._http.get("/api/v1/institutions")

    def currencies(self) -> Any:
        return self._http.get("/api/v1/currency")

    def countries(self) -> Any:
        return self._http.get("/api/v1/countries")

    def business_types(self) -> Any:
        return self._http.get("/api/v1/businessType")

    def organizational_types(self) -> Any:
        return self._http.get("/api/v1/organizationalType")


class AsyncReferences:
    """Async references resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def banks(self) -> Any:
        return await self._http.get("/api/v1/banks")

    async def institutions(self) -> Any:
        return await self._http.get("/api/v1/institutions")

    async def currencies(self) -> Any:
        return await self._http.get("/api/v1/currency")

    async def countries(self) -> Any:
        return await self._http.get("/api/v1/countries")

    async def business_types(self) -> Any:
        return await self._http.get("/api/v1/businessType")

    async def organizational_types(self) -> Any:
        return await self._http.get("/api/v1/organizationalType")
