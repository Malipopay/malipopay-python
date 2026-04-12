"""SMS resource for MaliPoPay API."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote


class Sms:
    """Send single, bulk, and scheduled SMS messages."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def send(self, params: Dict[str, Any]) -> Any:
        return self._http.post("/sms/", params)

    def send_bulk(self, params: Dict[str, Any]) -> Any:
        return self._http.post("/sms/bulk", params)

    def schedule(self, params: Dict[str, Any]) -> Any:
        return self._http.post("/sms/schedule", params)

    def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/sms/", params)

    def get(self, id: str) -> Any:
        return self._http.get(f"/sms/{quote(id, safe='')}")

    def search(self, params: Dict[str, Any]) -> Any:
        return self._http.get("/sms/search", params)


class AsyncSms:
    """Async SMS resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def send(self, params: Dict[str, Any]) -> Any:
        return await self._http.post("/sms/", params)

    async def send_bulk(self, params: Dict[str, Any]) -> Any:
        return await self._http.post("/sms/bulk", params)

    async def schedule(self, params: Dict[str, Any]) -> Any:
        return await self._http.post("/sms/schedule", params)

    async def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/sms/", params)

    async def get(self, id: str) -> Any:
        return await self._http.get(f"/sms/{quote(id, safe='')}")

    async def search(self, params: Dict[str, Any]) -> Any:
        return await self._http.get("/sms/search", params)
