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
# Collect from a phone
payment = client.payments.collect({
    "description": "Order #1234",
    "amount": 10000,
    "phoneNumber": "255712345678",
    "reference": "ORDER-1234",  # your own, so you can find the payment again
})

# What is the payment's status?
status = client.payments.verify("ML00001")

# Find it by your own reference
found = client.payments.search({"customerReference": "ORDER-1234"})

# A page where the customer pays
link = client.payments.create_link({"amount": 25000, "phoneNumber": "255712345678"})
```

Amounts are whole shillings. Every field is in the [payments guide](docs/payments.md).

### Customers

```python
# The name the network has for a number
customer = client.customers.verify("255712345678")

# A customer you have
known = client.customers.get_by_phone("255712345678")
```

A customer is saved by itself when you collect from a number or make an invoice for one.

### Invoices

```python
invoice = client.invoices.create({
    "type": "INVOICE",
    "customer": {
        "firstname": "John",
        "lastname": "Doe",
        "phoneNumber": "255712345678",
    },
    "items": [
        {"name": "Web development", "description": "Web development", "quantity": 1, "unit_price": 500000, "tax_code": 1},
    ],
    "due_date": "2027-05-01",
})

# Cash, or a transfer that did not come through Malipopay
client.invoices.record_payment({
    "invoice_no": "INV-0042",
    "amount": 500000,
    "channel": "CASH",
})
```

Every field is in the [invoice guide](docs/invoices.md).

### Products and tariffs

```python
products = client.products.list()
product = client.products.get("64a1b2c3d4e5f6a7b8c9d0e1")

# What a payment of this size costs
tariffs = client.transactions.tariffs({
    "amount": 50000,
    "provider": "Vodacom",
    "category": "C2B",
    "network": "on",
})
```

### Account

```python
reconciliation = client.account.reconciliation()
one = client.account.get_reconciliation("ML00001")
```

These calls take no filters: they return the whole report. `account.search_reconciliation` does not work yet: use `account.get_reconciliation(reference)`.

### Calls that need a dashboard sign-in

These calls are in the SDK, but the server answers an API key with an error. They need a dashboard sign-in and are not open to API keys yet. Use the [dashboard](https://pay.malipopay.co.tz) for now.

| Call | What it does |
| --- | --- |
| `payments.disburse` | Send money out |
| `payments.approve` | Approve a payout |
| `payments.confirm_approval` | Confirm an approval with its code |
| `payments.dashboard` | Totals for the dashboard |
| `payments.report` | The payment report |
| `customers.create` | Add a customer |
| `customers.list` | List your customers |
| `customers.search` | Search your customers |
| `invoices.update` | Change an invoice |
| `invoices.approve_draft` | Turn a draft into an invoice |
| `invoices.next_invoice_no` | The next invoice number |
| `invoices.dashboard` | Invoice totals |
| `products.create` | Add a product |
| `products.update` | Change a product |
| `transactions.list` | List transactions |
| `transactions.get` | One transaction |
| `transactions.search` | Search transactions |
| `transactions.paginate` | Transactions of a period |
| `account.transactions` | Account transactions |
| `account.search_transactions` | Search account transactions |
| `account.get_transaction` | One account transaction |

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

