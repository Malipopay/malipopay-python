# Malipopay Python SDK

Official Python SDK for the [Malipopay](https://malipopay.co.tz) payment platform. Accept payments via Mobile Money (M-Pesa, Airtel Money, Mixx/YAS, Halopesa, T-Pesa), Bank Transfer (CRDB, NMB), USSD, and Card (Visa, Mastercard) in Tanzania.

## Installation

```bash
pip install malipopay
```

## Quick Start

```python
from malipopay import Malipopay

client = Malipopay("your-api-key")

# Collect payment via mobile money
payment = client.payments.collect({
    "description": "Order #1234",
    "amount": 10000,
    "phoneNumber": "255712345678",
})

print(payment["reference"])  # "PAY-abc123"
```

### Async Usage

```python
import asyncio
from malipopay import AsyncMalipopay

async def main():
    async with AsyncMalipopay("your-api-key") as client:
        payment = await client.payments.collect({
            "description": "Order #1234",
            "amount": 10000,
            "phoneNumber": "255712345678",
        })
        print(payment["reference"])

asyncio.run(main())
```

## Configuration

```python
client = Malipopay(
    "your-api-key",
    environment="uat",           # "production" (default) or "uat"
    timeout=65.0,                # For every call, in seconds. Default: 30 for reads, 65 for payments
    webhook_secret="whsec_...",  # For webhook signature verification
)
```

Reads (lists, searches, status checks) are repeated twice by themselves after a 429, a 5xx or a timeout, and a payment is always sent once, whatever you set. `retries` changes the number for reads only. See [Configuration](docs/configuration.md#retries).

## Usage

### Payments

```python
# Collect payment
payment = client.payments.collect({
    "description": "Order #1234",
    "amount": 10000,
    "phoneNumber": "255712345678",
})

# Disburse funds
payout = client.payments.disburse({
    "description": "Salary payment",
    "amount": 50000,
    "phoneNumber": "255712345678",
})

# Verify payment status
status = client.payments.verify("PAY-abc123")

# Search payments
results = client.payments.search({
    "status": "SUCCESSFUL",
    "dateFrom": "2026-01-01",
    "dateTo": "2026-03-31",  # included
})

# Create payment link
link = client.payments.create_link({
    "amount": 25000,
    "phoneNumber": "255712345678",
})
```

### Customers

```python
# Create customer
customer = client.customers.create({
    "phoneNumber": "255712345678",
    "firstname": "John",
    "lastname": "Doe",
    "email": "john@example.com",
})

# Search customers
customers = client.customers.search({"query": "John"})

# Verify customer
verified = client.customers.verify("255712345678")
```

### Invoices

```python
# Create invoice
invoice = client.invoices.create({
    "customer": "customer-id",
    "items": [
        {"description": "Web Development", "quantity": 1, "unitPrice": 500000},
    ],
    "dueDate": "2026-05-01",
    "currency": "TZS",
    "taxRate": 18,
})

# Record payment against invoice
client.invoices.record_payment({
    "invoiceId": "invoice-id",
    "amount": 500000,
    "reference": "PAY-abc123",
})
```

### Products

```python
product = client.products.create({
    "name": "Monthly Subscription",
    "price": 25000,
    "currency": "TZS",
    "category": "subscription",
})
```

### Transactions

```python
transactions = client.transactions.list()
tx = client.transactions.get("tx-id")
found = client.transactions.search({"query": "ML00001"})  # text only
march = client.transactions.paginate({"dateFrom": "2026-03-01", "dateTo": "2026-03-31"})
```

### Account

```python
balance = client.account.transactions()
reconciliation = client.account.reconciliation()
```

The account calls take no filters: they return the whole report. `account.search_transactions` and `account.search_reconciliation` do not work yet. Use `transactions.search` and `account.get_reconciliation(reference)` instead.

### SMS

```python
# Send single SMS
client.sms.send({
    "sender": "MALIPOPAY",
    "phoneNumber": "255712345678",
    "message": "Your payment was received!",
})

# Send bulk SMS
client.sms.send_bulk({
    "sender": "MALIPOPAY",
    "phoneNumber": ["255712345678", "255713456789"],
    "message": "Special offer!",
})
```

### Reference Data

```python
banks = client.references.banks()
currencies = client.references.currencies()
countries = client.references.countries()
```

## Webhook Handling

```python
from malipopay import Malipopay

client = Malipopay("your-api-key", webhook_secret="whsec_your_secret")

# Verify and parse webhook
event = client.webhooks.construct_event(
    payload=raw_body,                                  # request body as string or bytes
    signature=request.headers["x-malipopay-signature"],  # signature header
)

if event["event"] == "payment.confirmed":
    # Also comes for a part payment. order_total is yours: what the order costs in your own records.
    total = order_total(event["customerReference"])
    if event["status"] in ("SUCCESSFUL", "PAID") and total is not None and event["amount"] >= total:
        print("Paid in full:", event["reference"], event["amount"])
    else:
        print("Not paid in full:", event["reference"], event["amount"], event["status"])
elif event["event"] == "payment.failed":
    print("Not paid:", event["reference"], event["message"])
```

### Flask Example

```python
from flask import Flask, request
from malipopay import Malipopay, MalipopayError

app = Flask(__name__)
client = Malipopay("your-api-key", webhook_secret="whsec_your_secret")

@app.route("/webhooks", methods=["POST"])
def handle_webhook():
    try:
        event = client.webhooks.construct_event(
            payload=request.get_data(as_text=True),
            signature=request.headers.get("x-malipopay-signature", ""),
        )
        print(f"Event: {event['event']}, {event['reference']}")
        return {"received": True}
    except MalipopayError as e:
        return {"error": str(e)}, 400
```

## Error Handling

```python
from malipopay import Malipopay, AuthenticationError, ValidationError

try:
    client.payments.collect({...})
except AuthenticationError:
    print("Invalid API key")
except ValidationError as e:
    print(f"Validation failed: {e.message}")
```

After a `ConnectionError` or a 5xx on a payment call, the payment may exist. Check its status by reference before you send it again: see [Error handling](docs/error-handling.md#when-a-payment-call-gets-no-clear-answer).

Error types: `AuthenticationError` (401), `PermissionError` (403), `NotFoundError` (404), `ValidationError` (422), `RateLimitError` (429), `ApiError` (5xx), `ConnectionError` (network).

## Requirements

- Python 3.8+
- Malipopay API key ([get one here](https://app.malipopay.co.tz))

## License

MIT


---

## See Also

| SDK | Install |
|-----|---------|
| [Node.js](https://github.com/Malipopay/malipopay-node) | `npm install malipopay` |
| [Python](https://github.com/Malipopay/malipopay-python) | `pip install malipopay` |
| [PHP](https://github.com/Malipopay/malipopay-php) | `composer require malipopay/malipopay-php` |
| [Java](https://github.com/Malipopay/malipopay-java) | Maven / Gradle |
| [.NET](https://github.com/Malipopay/malipopay-dotnet) | `dotnet add package Malipopay` |
| [Ruby](https://github.com/Malipopay/malipopay-ruby) | `gem install malipopay` |

[API Reference](https://developers.malipopay.co.tz) | [OpenAPI Spec](https://github.com/Malipopay/malipopay-openapi) | [Test Scenarios](https://github.com/Malipopay/malipopay-sdk-tests)

