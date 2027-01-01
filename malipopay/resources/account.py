"""Account resource for Malipopay API."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote


class Account:
    """Access accounting data: transactions, reconciliation, financial reports."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def transactions(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/account/allTransaction", params)

    def search_transactions(self, params: Dict[str, Any]) -> Any:
        """Does not work yet. Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get("/api/v1/account/transaction/search", params)

    def get_transaction(self, id: str) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return self._http.get(f"/api/v1/account/transaction/{quote(id, safe='')}")

    def reconciliation(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/account/reconciliation", params)

    def search_reconciliation(self, params: Dict[str, Any]) -> Any:
        """Does not work yet. Use ``get_reconciliation``."""
        return self._http.get("/api/v1/account/reconciliation/search", params)

    def get_reconciliation(self, reference: str) -> Any:
        return self._http.get(f"/api/v1/account/reconciliation/{quote(reference, safe='')}")

    def financial_position(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/account/financialPosition", params)

    def income_statement(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/account/incomeStatement", params)

    def general_ledger(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/account/generalLedger", params)

    def trial_balance(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return self._http.get("/api/v1/account/trialBalance", params)


class AsyncAccount:
    """Async account resource."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def transactions(self, params: Optional[Dict[str, Any]] = None) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/account/allTransaction", params)

    async def search_transactions(self, params: Dict[str, Any]) -> Any:
        """Does not work yet. Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get("/api/v1/account/transaction/search", params)

    async def get_transaction(self, id: str) -> Any:
        """Needs a dashboard sign-in, not open to API keys yet."""
        return await self._http.get(f"/api/v1/account/transaction/{quote(id, safe='')}")

    async def reconciliation(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/account/reconciliation", params)

    async def search_reconciliation(self, params: Dict[str, Any]) -> Any:
        """Does not work yet. Use ``get_reconciliation``."""
        return await self._http.get("/api/v1/account/reconciliation/search", params)

    async def get_reconciliation(self, reference: str) -> Any:
        return await self._http.get(f"/api/v1/account/reconciliation/{quote(reference, safe='')}")

    async def financial_position(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/account/financialPosition", params)

    async def income_statement(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/account/incomeStatement", params)

    async def general_ledger(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/account/generalLedger", params)

    async def trial_balance(self, params: Optional[Dict[str, Any]] = None) -> Any:
        return await self._http.get("/api/v1/account/trialBalance", params)
