# Getting Started with Malipopay Python SDK

## Prerequisites

- **Python 3.8+** (the SDK uses type hints and `httpx` for HTTP)
- A Malipopay account at [app.malipopay.co.tz](https://app.malipopay.co.tz)
- An API key (see below)

## Installation

```bash
pip install malipopay
```

Or with Poetry:

```bash
poetry add malipopay
```

## Getting Your API Key

1. **Sign up** at [app.malipopay.co.tz](https://app.malipopay.co.tz) and verify your email.
2. **Create a project** from the dashboard. Each project represents a business or application.
3. Navigate to **Settings > API Keys** in the sidebar.
4. Click **Generate New Key**. Copy the key immediately -- it will not be shown again.
5. Store the key in an environment variable (never commit it to source control):

```bash
# .env
MALIPOPAY_API_KEY=mpk_live_xxxxxxxxxxxxxxxxxxxx
```

> **Tip:** Generate a separate key for each environment (development, staging, production). You can revoke any key from the same Settings page.

## Your First Payment in 5 Lines

```python
import os
from malipopay import Malipopay

client = Malipopay(os.environ["MALIPOPAY_API_KEY"])

payment = client.payments.collect({
    "description": "Order #1234",
    "amount": 15000,
    "phoneNumber": "255712345678",
})

print(payment)  # {"reference": "MPP-...", "status": "PENDING", ...}
```

This sends a USSD push to the customer's phone. They confirm the payment on their handset, and Malipopay notifies you via webhook once it completes.

## Sync vs Async Client

The SDK provides two client classes:

- **`Malipopay`** -- synchronous, uses `httpx.Client` under the hood. Good for scripts, Django, Flask, and simple applications.
- **`AsyncMalipopay`** -- asynchronous, uses `httpx.AsyncClient`. Use this with FastAPI, aiohttp, or any `asyncio`-based application.

### Synchronous

```python
from malipopay import Malipopay

client = Malipopay(os.environ["MALIPOPAY_API_KEY"])
payment = client.payments.collect({
    "description": "Order #1234",
    "amount": 15000,
    "phoneNumber": "255712345678",
})
client.close()
```

### Asynchronous

```python
import asyncio
from malipopay import AsyncMalipopay

async def main():
    client = AsyncMalipopay(os.environ["MALIPOPAY_API_KEY"])
    payment = await client.payments.collect({
        "description": "Order #1234",
        "amount": 15000,
        "phoneNumber": "255712345678",
    })
    print(payment)
    await client.close()

asyncio.run(main())
```

Both clients support context managers (see [Configuration](./configuration.md) for details).

## Choosing an Environment

Malipopay provides two environments:

| Environment    | Base URL                              | Use for                        |
| -------------- | ------------------------------------- | ------------------------------ |
| `"production"` | `https://core-prod.malipopay.co.tz`  | Live transactions, real money  |
| `"uat"`        | `https://core-uat.malipopay.co.tz`   | Testing, sandbox transactions  |

By default the SDK connects to **production**. Switch to UAT for development and testing:

```python
client = Malipopay(os.environ["MALIPOPAY_API_KEY"], environment="uat")
```

UAT uses the same API surface but does not move real money. Use it freely during development -- no charges apply.

## Project Structure

The SDK is organized around resource namespaces that mirror the Malipopay API:

```
client.payments       # Collections, payment links, status
client.customers      # Customer management and lookup
client.invoices       # Invoice creation, payment recording, approval
client.products       # Product catalog
client.transactions   # Transaction history
client.account        # Account information
client.sms            # SMS messaging
client.references     # Reference data (banks, currencies, countries)
client.webhooks       # Webhook signature verification
```

## Next Steps

- [Payments Guide](./payments.md) -- collect money from a phone, and share payment links
- [Customers Guide](./customers.md) -- check a number, and look a customer up
- [Invoices Guide](./invoices.md) -- bill a customer, and record what they pay
- [Webhooks Guide](./webhooks.md) -- receive real-time payment notifications
- [Error Handling](./error-handling.md) -- handle API errors gracefully
- [SMS Guide](./sms.md) -- send transactional and bulk SMS
- [Configuration](./configuration.md) -- advanced SDK configuration
