"""Malipopay SDK client classes (sync and async)."""

from __future__ import annotations

from typing import Optional

from .http_client import BASE_URLS, AsyncHttpClient, HttpClient
from .resources.account import Account, AsyncAccount
from .resources.customers import AsyncCustomers, Customers
from .resources.invoices import AsyncInvoices, Invoices
from .resources.payments import AsyncPayments, Payments
from .resources.products import AsyncProducts, Products
from .resources.references import AsyncReferences, References
from .resources.sms import AsyncSms, Sms
from .resources.transactions import AsyncTransactions, Transactions
from .webhooks import Webhooks


class Malipopay:
    """Synchronous Malipopay API client.

    ``retries`` is how often a read is repeated (default 2). It is for reads only:
    a payment, and every other call that creates, sends or changes something, is
    sent once whatever you set.

    ``timeout`` is in seconds and applies to every call. Left out, a read waits 30
    seconds, and everything that is sent once waits 65.

    Usage::

        from malipopay import Malipopay

        client = Malipopay("your-api-key")
        payment = client.payments.collect({
            "description": "Order #1234",
            "amount": 10000,
            "phoneNumber": "255712345678",
        })
    """

    def __init__(
        self,
        api_key: str,
        *,
        environment: str = "production",
        base_url: Optional[str] = None,
        timeout: Optional[float] = None,
        retries: Optional[int] = None,
        webhook_secret: Optional[str] = None,
    ) -> None:
        if not api_key:
            raise ValueError(
                "Malipopay API key is required. Get yours at https://app.malipopay.co.tz"
            )

        resolved_base_url = base_url or BASE_URLS.get(environment, BASE_URLS["production"])

        self._http = HttpClient(
            base_url=resolved_base_url,
            api_key=api_key,
            timeout=timeout,
            retries=retries,
        )

        self.payments = Payments(self._http)
        self.customers = Customers(self._http)
        self.invoices = Invoices(self._http)
        self.products = Products(self._http)
        self.transactions = Transactions(self._http)
        self.account = Account(self._http)
        self.sms = Sms(self._http)
        self.references = References(self._http)
        self.webhooks = Webhooks(webhook_secret)

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._http.close()

    def __enter__(self) -> "Malipopay":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()


class AsyncMalipopay:
    """Asynchronous Malipopay API client.

    ``retries`` is how often a read is repeated (default 2). It is for reads only:
    a payment, and every other call that creates, sends or changes something, is
    sent once whatever you set.

    ``timeout`` is in seconds and applies to every call. Left out, a read waits 30
    seconds, and everything that is sent once waits 65.

    Usage::

        import asyncio
        from malipopay import AsyncMalipopay

        async def main():
            client = AsyncMalipopay("your-api-key")
            payment = await client.payments.collect({
                "description": "Order #1234",
                "amount": 10000,
                "phoneNumber": "255712345678",
            })
            await client.close()

        asyncio.run(main())
    """

    def __init__(
        self,
        api_key: str,
        *,
        environment: str = "production",
        base_url: Optional[str] = None,
        timeout: Optional[float] = None,
        retries: Optional[int] = None,
        webhook_secret: Optional[str] = None,
    ) -> None:
        if not api_key:
            raise ValueError(
                "Malipopay API key is required. Get yours at https://app.malipopay.co.tz"
            )

        resolved_base_url = base_url or BASE_URLS.get(environment, BASE_URLS["production"])

        self._http = AsyncHttpClient(
            base_url=resolved_base_url,
            api_key=api_key,
            timeout=timeout,
            retries=retries,
        )

        self.payments = AsyncPayments(self._http)
        self.customers = AsyncCustomers(self._http)
        self.invoices = AsyncInvoices(self._http)
        self.products = AsyncProducts(self._http)
        self.transactions = AsyncTransactions(self._http)
        self.account = AsyncAccount(self._http)
        self.sms = AsyncSms(self._http)
        self.references = AsyncReferences(self._http)
        self.webhooks = Webhooks(webhook_secret)

    async def close(self) -> None:
        """Close the underlying async HTTP client."""
        await self._http.close()

    async def __aenter__(self) -> "AsyncMalipopay":
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()
