"""Payments resource for Malipopay API."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote

from ..filters import report_dates, with_dates, with_skip


class Payments:
    """Manage payments: collect, share payment links, verify, and more."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def initiate(self, params: Dict[str, Any]) -> Any:
        return self._http.post("/api/v1/payment", params)

    def collect(self, params: Dict[str, Any]) -> Any:
        return self._http.post("/api/v1/payment/collection", params)

    def disburse(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.post("/api/v1/payment/disbursement", params)

    def pay_now(self, params: Dict[str, Any]) -> Any:
        return self._http.post("/api/v1/payment/now", params)

    def verify(self, reference: str) -> Any:
        return self._http.get(f"/api/v1/payment/verify/{quote(reference, safe='')}")

    def get(self, reference: str) -> Any:
        return self._http.get(f"/api/v1/payment/reference/{quote(reference, safe='')}")

    def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/payment", with_skip(with_dates(params)))

    def search(self, params: Dict[str, Any]) -> Any:
        return self._http.get("/api/v1/payment/search", with_skip(with_dates(params)))

    def approve(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.post("/api/v1/payment/approve", params)

    def confirm_approval(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.post("/api/v1/payment/approve/confirm", params)

    def retry(self, reference: str) -> Any:
        return self._http.get(f"/api/v1/payment/retry/{quote(reference, safe='')}")

    def create_link(self, params: Dict[str, Any]) -> Any:
        return self._http.post("/api/v1/payment/link", params)

    def create_link_v2(self, params: Dict[str, Any]) -> Any:
        return self._http.put("/api/v1/payment", params)

    def dashboard(self) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/payment/dashboard")

    def report(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.post("/api/v1/payment/report", report_dates(params))


class AsyncPayments:
    """Async payments resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def initiate(self, params: Dict[str, Any]) -> Any:
        return await self._http.post("/api/v1/payment", params)

    async def collect(self, params: Dict[str, Any]) -> Any:
        return await self._http.post("/api/v1/payment/collection", params)

    async def disburse(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.post("/api/v1/payment/disbursement", params)

    async def pay_now(self, params: Dict[str, Any]) -> Any:
        return await self._http.post("/api/v1/payment/now", params)

    async def verify(self, reference: str) -> Any:
        return await self._http.get(f"/api/v1/payment/verify/{quote(reference, safe='')}")

    async def get(self, reference: str) -> Any:
        return await self._http.get(f"/api/v1/payment/reference/{quote(reference, safe='')}")

    async def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/payment", with_skip(with_dates(params)))

    async def search(self, params: Dict[str, Any]) -> Any:
        return await self._http.get("/api/v1/payment/search", with_skip(with_dates(params)))

    async def approve(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.post("/api/v1/payment/approve", params)

    async def confirm_approval(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.post("/api/v1/payment/approve/confirm", params)

    async def retry(self, reference: str) -> Any:
        return await self._http.get(f"/api/v1/payment/retry/{quote(reference, safe='')}")

    async def create_link(self, params: Dict[str, Any]) -> Any:
        return await self._http.post("/api/v1/payment/link", params)

    async def create_link_v2(self, params: Dict[str, Any]) -> Any:
        return await self._http.put("/api/v1/payment", params)

    async def dashboard(self) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/payment/dashboard")

    async def report(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.post("/api/v1/payment/report", report_dates(params))
