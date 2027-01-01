# Payments

Payments are the core of Malipopay. The SDK supports three payment flows: **Collection** (receiving money), **Disbursement** (sending money out), and **Payment Links** (shareable payment pages). All amounts are in whole shillings -- for TZS, `15000` means TZS 15,000.

## Payment Types at a Glance

| Type           | Direction        | Method                       | When to use                                |
| -------------- | ---------------- | ---------------------------- | ------------------------------------------ |
| Collection     | Customer -> You  | `payments.collect()`         | Receive payment for goods/services         |
| Disbursement   | You -> Recipient | `payments.disburse()`        | Pay suppliers, salaries, refunds           |
| Payment Link   | Customer -> You  | `payments.create_link()`     | Share a payment page via SMS or WhatsApp   |
| Generic        | Either           | `payments.initiate()`        | Advanced: full control over payment mode   |

## Mobile Money Collection

When you collect via mobile money, Malipopay sends a USSD push to the customer's phone. The customer confirms the payment on their handset (entering their PIN), and the funds settle into your Malipopay account.

### Supported Providers

- **M-Pesa** (Vodacom Tanzania) -- phone numbers starting with `2557xx`
- **Airtel Money** (Airtel Tanzania) -- phone numbers starting with `25578x`, `25568x`
- **Tigo Pesa / MiX by Yas** -- phone numbers starting with `25571x`, `25565x`
- **Halopesa** (Halotel) -- phone numbers starting with `25562x`
- **T-Pesa** (TTCL)
- **CRDB Bank** and **NMB Bank** -- bank transfers
- **USSD** (*146*08#) -- manual USSD payment
- **Card** (Visa/Mastercard)

The SDK automatically routes to the correct provider based on the phone number prefix.

### Basic Collection

```python
import os
from malipopay import Malipopay

client = Malipopay(os.environ["MALIPOPAY_API_KEY"])

payment = client.payments.collect({
    "description": "Order #5678 - 2x Kilimanjaro T-Shirts",
    "amount": 45000,                  # TZS 45,000
    "phoneNumber": "255712345678",    # Customer's M-Pesa number
})

print(payment["reference"])  # "MPP-abc123..."
print(payment["status"])     # "PROCESSING": waiting for the customer to confirm
```

After this call returns, the customer sees a USSD prompt on their phone. The payment then becomes `SUCCESSFUL` or `FAILED`, depending on their action.

### Collection with a Custom Reference

Provide your own reference to correlate payments with your internal system:

```python
payment = client.payments.collect({
    "description": "Invoice INV-2024-0042",
    "amount": 150000,
    "phoneNumber": "255784567890",
    "reference": "INV-2024-0042",
})
```

## Disbursement

Disbursements send money from your Malipopay account to a mobile money wallet or bank account. Common uses: paying suppliers, sending salary, processing refunds.

```python
payout = client.payments.disburse({
    "description": "Salary - January 2024 - John Doe",
    "amount": 800000,                 # TZS 800,000
    "phoneNumber": "255654321000",
})

print(payout["reference"])  # "MPP-xyz789..."
print(payout["status"])     # "PENDING"
```

> **Important:** Disbursements debit your Malipopay float balance. Ensure you have sufficient funds before initiating a payout.

## Payment Verification

After initiating a collection, the payment starts in `PENDING` status. You should verify the payment to check its final state.

### Approach 1: Poll for Status

```python
import time


def wait_for_payment(client, reference, max_attempts=10, delay=5):
    for _ in range(max_attempts):
        result = client.payments.verify(reference)

        if result["status"] in ("SUCCESSFUL", "PAID"):
            print("Payment successful!")
            return result

        if result["status"] in ("FAILED", "REJECTED", "CUSTOMER_REJECTED", "CANCELLED", "EXPIRED"):
            raise Exception(f"Payment {result['status']}: {reference}")

        # Still open: wait and look again
        time.sleep(delay)

    # Not an answer: the customer can still pay. Keep checking, do not collect again.
    raise Exception(f"Payment {reference} is still open")


# Usage
payment = client.payments.collect({
    "description": "Order #9999",
    "amount": 30000,
    "phoneNumber": "255712345678",
})

confirmed = wait_for_payment(client, payment["reference"])
```

### Approach 2: Use Webhooks (Recommended)

Instead of polling, configure a webhook endpoint to receive real-time notifications. See the [Webhooks Guide](./webhooks.md) for setup instructions. The typical flow is:

1. Call `payments.collect()` -- returns immediately with `PENDING` status
2. Return a "payment initiated" response to your frontend
3. Receive a `payment.confirmed` or `payment.failed` webhook
4. Update your order/invoice status accordingly

## Payment Links

Payment links create a shareable URL that customers can use to pay:

```python
link = client.payments.create_link({
    "amount": 50000,
    "phoneNumber": "255712345678",
})

print(link["link"])  # "https://pay.malipopay.co.tz/..."
# Send this URL to the customer via SMS, WhatsApp, or email
```

## Retry Failed Collections

If a collection has failed (e.g., the customer did not respond in time), you can send the prompt again. Check its status first: a payment that is still pending can still be paid, and another prompt could make the customer pay twice.

```python
client.payments.retry("MPP-abc123")  # sends a new USSD prompt
```

> **Note:** Only failed collections can be retried. Completed or reversed payments cannot be retried.

## Searching and Listing Payments

### List All Payments

```python
payments = client.payments.list()
```

### List with Filters

```python
payments = client.payments.list({
    "status": "SUCCESSFUL",
    "dateFrom": "2024-01-01",
    "dateTo": "2024-01-31",  # included
    "page": 1,
    "limit": 50,
})
```

### Search Payments

```python
results = client.payments.search({
    "customerReference": "ORDER-5678",  # your own reference
    "status": "SUCCESSFUL",
})
```

### Get a Specific Payment

```python
payment = client.payments.get("MPP-abc123")
```

## Async Examples

All payment methods are available on `AsyncMalipopay` with `await`:

```python
import asyncio
from malipopay import AsyncMalipopay

async def main():
    async with AsyncMalipopay(os.environ["MALIPOPAY_API_KEY"]) as client:
        # Collect
        payment = await client.payments.collect({
            "description": "Async order #100",
            "amount": 25000,
            "phoneNumber": "255712345678",
        })

        # Disburse
        payout = await client.payments.disburse({
            "description": "Refund for order #99",
            "amount": 25000,
            "phoneNumber": "255754321000",
        })

        # Verify
        result = await client.payments.verify(payment["reference"])
        print(result["status"])

asyncio.run(main())
```

### FastAPI Example

```python
from fastapi import FastAPI
from malipopay import AsyncMalipopay

app = FastAPI()
client = AsyncMalipopay(os.environ["MALIPOPAY_API_KEY"])


@app.post("/checkout")
async def checkout(order_id: str, amount: int, phone: str):
    payment = await client.payments.collect({
        "description": f"Order {order_id}",
        "amount": amount,
        "phoneNumber": phone,
    })
    return {"reference": payment["reference"], "status": payment["status"]}


@app.on_event("shutdown")
async def shutdown():
    await client.close()
```

## Payment Statuses

| Status | Meaning |
| ------ | ------- |
| `SUCCESSFUL`, `PAID` | The money arrived |
| `PARTIAL` | Part of the amount arrived, the rest can still be paid |
| `PENDING`, `PROCESSING`, `PROCESSED`, `APPROVED` | Still open: the customer can still pay, or the payout is on its way |
| `AWAITING_APPROVAL` | Waiting for someone in your business to approve it |
| `SUSPENDED` | Paused by your business |
| `FAILED`, `REJECTED`, `CUSTOMER_REJECTED`, `CANCELLED`, `EXPIRED` | Closed without payment |

Treat a status you do not know as still open, and do not collect again because of it.

## Common Patterns

### E-commerce Checkout

```python
from malipopay import Malipopay, ValidationError

client = Malipopay(os.environ["MALIPOPAY_API_KEY"])


def process_checkout(order_id: str, amount: int, phone: str):
    try:
        payment = client.payments.collect({
            "description": f"Order {order_id}",
            "amount": amount,
            "phoneNumber": phone,
            "reference": order_id,
        })

        # Store reference in your database
        db.orders.update(order_id, payment_reference=payment["reference"])

        return {"reference": payment["reference"], "status": "PENDING"}

    except ValidationError as e:
        return {"error": "Invalid payment details", "message": str(e)}
```

### Batch Disbursements

```python
def pay_employees(payroll):
    results = []
    for employee in payroll:
        try:
            payout = client.payments.disburse({
                "description": f"Salary - {employee['name']}",
                "amount": employee["amount"],
                "phoneNumber": employee["phone"],
            })
            results.append({"name": employee["name"], "reference": payout["reference"], "status": "initiated"})
        except Exception as e:
            # A lost answer can still be a payout that went out: check it before paying again.
            results.append({"name": employee["name"], "error": str(e), "status": "check first"})
    return results


# Usage
payroll = [
    {"name": "Amina Hassan", "phone": "255712345678", "amount": 1200000},
    {"name": "Juma Bakari", "phone": "255754321000", "amount": 950000},
    {"name": "Fatma Ngowi", "phone": "255687654321", "amount": 1100000},
]
results = pay_employees(payroll)
```

## Next Steps

- [Webhooks](./webhooks.md) -- receive real-time payment status updates
- [Invoices](./invoices.md) -- create invoices and record payments against them
- [Error Handling](./error-handling.md) -- handle payment errors gracefully
