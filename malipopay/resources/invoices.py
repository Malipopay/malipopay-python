"""Invoices resource for Malipopay API."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote

from ..filters import with_skip


class Invoices:
    """Manage invoices: create, list, record payments, approve drafts."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def create(self, params: Dict[str, Any]) -> Any:
        return self._http.post("/api/v1/invoice", params)

    def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/invoice", with_skip(params))

    def get(self, id: str) -> Any:
        return self._http.get(f"/api/v1/invoice/{quote(id, safe='')}")

    def get_by_number(self, invoice_no: str) -> Any:
        return self._http.get(f"/api/v1/invoice/invoice/{quote(invoice_no, safe='')}")

    def update(self, id: str, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.put(f"/api/v1/invoice/{quote(id, safe='')}", params)

    def record_payment(self, params: Dict[str, Any]) -> Any:
        return self._http.post("/api/v1/invoice/record-payment", params)

    def approve_draft(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.post("/api/v1/invoice/approve-draft", params)

    def next_invoice_no(self) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/invoice/next-invoice-no")

    def dashboard(self) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/invoice/dashboard")


class AsyncInvoices:
    """Async invoices resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def create(self, params: Dict[str, Any]) -> Any:
        return await self._http.post("/api/v1/invoice", params)

    async def list(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/invoice", with_skip(params))

    async def get(self, id: str) -> Any:
        return await self._http.get(f"/api/v1/invoice/{quote(id, safe='')}")

    async def get_by_number(self, invoice_no: str) -> Any:
        return await self._http.get(f"/api/v1/invoice/invoice/{quote(invoice_no, safe='')}")

    async def update(self, id: str, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.put(f"/api/v1/invoice/{quote(id, safe='')}", params)

    async def record_payment(self, params: Dict[str, Any]) -> Any:
        return await self._http.post("/api/v1/invoice/record-payment", params)

    async def approve_draft(self, params: Dict[str, Any]) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.post("/api/v1/invoice/approve-draft", params)

    async def next_invoice_no(self) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/invoice/next-invoice-no")

    async def dashboard(self) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/invoice/dashboard")
