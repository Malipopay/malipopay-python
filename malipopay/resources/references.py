"""References resource for Malipopay API."""

from __future__ import annotations

from typing import Any


class References:
    """Access reference data: banks, currencies, countries, etc."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def banks(self) -> Any:
        return self._http.get("/api/v1/standard/banks")

    def institutions(self) -> Any:
        return self._http.get("/api/v1/standard/institutions")

    def currencies(self) -> Any:
        return self._http.get("/api/v1/standard/currency")

    def countries(self) -> Any:
        return self._http.get("/api/v1/standard/countries")

    def business_types(self) -> Any:
        return self._http.get("/api/v1/standard/businessType")

    def organizational_types(self) -> Any:
        return self._http.get("/api/v1/standard/organizationalType")


class AsyncReferences:
    """Async references resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def banks(self) -> Any:
        return await self._http.get("/api/v1/standard/banks")

    async def institutions(self) -> Any:
        return await self._http.get("/api/v1/standard/institutions")

    async def currencies(self) -> Any:
        return await self._http.get("/api/v1/standard/currency")

    async def countries(self) -> Any:
        return await self._http.get("/api/v1/standard/countries")

    async def business_types(self) -> Any:
        return await self._http.get("/api/v1/standard/businessType")

    async def organizational_types(self) -> Any:
        return await self._http.get("/api/v1/standard/organizationalType")
