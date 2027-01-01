# SMS

Malipopay includes SMS messaging alongside payments, so you can send transaction receipts, payment reminders, OTP codes, and promotional messages through a single integration.

## Sending a Single SMS

```python
import os
from malipopay import Malipopay

client = Malipopay(os.environ["MALIPOPAY_API_KEY"])

result = client.sms.send({
    "sender": "MYSHOP",                    # Your registered Sender ID
    "phoneNumber": "255712345678",          # Recipient in international format
    "message": "Your order #5678 has been confirmed. Total: TZS 45,000. Thank you!",
})

print(result)  # {"success": True, "code": 200, "message": "SMS sent"}
```

### Parameters

| Field         | Type  | Required | Description                                           |
| ------------- | ----- | -------- | ----------------------------------------------------- |
| `sender`      | `str` | Yes      | Your registered Sender ID (max 11 characters)         |
| `phoneNumber` | `str` | Yes      | Recipient number in `255xxxxxxxxx` format             |
| `message`     | `str` | Yes      | Message body (max 918 characters / 6 SMS segments)    |
| `provider`    | `str` | No       | Force a specific SMS route (usually auto-detected)    |

## Bulk SMS

Send the same message to multiple recipients in one call. This is more efficient than looping through individual `send()` calls.

```python
result = client.sms.send_bulk({
    "sender": "MYSHOP",
    "phoneNumber": [
        "255712345678",
        "255754321000",
        "255687654321",
        "255622111222",
    ],
    "message": "Flash Sale! 30% off all items this weekend at MYSHOP. Visit our store or order online.",
})

print(result)
```

### Parameters

| Field         | Type        | Required | Description                                       |
| ------------- | ----------- | -------- | ------------------------------------------------- |
| `sender`      | `str`       | Yes      | Your registered Sender ID                         |
| `phoneNumber` | `list[str]` | Yes      | List of recipient numbers in `255xxxxxxxxx` format |
| `message`     | `str`       | Yes      | Message body (same message sent to all recipients) |
| `provider`    | `str`       | No       | Force a specific SMS route                        |

## Scheduling SMS for Later Delivery

Schedule messages to be sent at a specific date and time. Useful for appointment reminders, payment due date alerts, or timed promotions.

```python
result = client.sms.schedule({
    "sender": "MYSHOP",
    "phoneNumber": ["255712345678", "255754321000"],
    "message": "Reminder: Your invoice INV-0042 of TZS 1,770,000 is due tomorrow. Pay via M-Pesa to avoid late fees.",
    "date": "2024-07-15T09:00:00.000Z",  # ISO 8601 format, UTC
})

print(result)
```

### Parameters

| Field         | Type        | Required | Description                                        |
| ------------- | ----------- | -------- | -------------------------------------------------- |
| `sender`      | `str`       | Yes      | Your registered Sender ID                          |
| `phoneNumber` | `list[str]` | Yes      | List of recipient numbers                          |
| `message`     | `str`       | Yes      | Message body                                       |
| `date`        | `str`       | Yes      | Delivery time in ISO 8601 format (e.g., `2024-07-15T09:00:00.000Z`) |

> **Tip:** Schedule messages during business hours (8 AM - 6 PM EAT) for better read rates. Avoid sending promotional SMS late at night.

## Listing and Searching SMS

### List Recent Messages

```python
messages = client.sms.list()
```

### List with Pagination

```python
messages = client.sms.list({"page": 1, "limit": 25})
```

### Get a Specific SMS

```python
sms = client.sms.get("64a1b2c3d4e5f6a7b8c9d0e1")
```

### Search Messages

```python
results = client.sms.search({"query": "invoice"})
```

## Sender ID Guidelines

A Sender ID is the name that appears as the "from" field on the recipient's phone. In Tanzania:

- **Maximum 11 characters** -- alphanumeric only, no spaces or special characters.
- **Must be registered** -- contact Malipopay support to register your Sender ID before use.
- **One ID per business** is typical, but you can register multiple.
- **Avoid generic names** like `INFO`, `ALERT`, or `SMS` -- these are often blocked by carriers.

## Common Patterns

### Payment Receipt

```python
def send_receipt(client, phone, reference, amount):
    client.sms.send({
        "sender": "MYSHOP",
        "phoneNumber": phone,
        "message": f"Payment received! Ref: {reference}. Amount: TZS {amount:,}. Thank you for shopping with us.",
    })
```

### Invoice Reminder (Scheduled)

```python
from datetime import datetime, timedelta


def schedule_invoice_reminder(client, phones, invoice_ref, amount, due_date):
    # Send reminder one day before due date at 9 AM
    reminder = datetime.fromisoformat(due_date) - timedelta(days=1)
    reminder = reminder.replace(hour=9, minute=0, second=0)

    client.sms.schedule({
        "sender": "MYSHOP",
        "phoneNumber": phones,
        "message": f"Reminder: Invoice {invoice_ref} of TZS {amount:,} is due tomorrow. Please make payment to avoid late fees.",
        "date": reminder.isoformat() + "Z",
    })
```

### Post-Collection Confirmation (in Webhook Handler)

```python
def on_payment_confirmed(client, event):
    # paid_in_full is in the webhook guide: payment.confirmed also comes for a part payment.
    if not paid_in_full(event):
        return

    client.sms.send({
        "sender": "MYSHOP",
        "phoneNumber": event["customer"]["phoneNumber"],
        "message": f"Confirmed: TZS {event['amount']:,} received. Ref: {event['reference']}. Thank you!",
    })
```

## Async Examples

```python
import asyncio
from malipopay import AsyncMalipopay

async def main():
    async with AsyncMalipopay(os.environ["MALIPOPAY_API_KEY"]) as client:
        # Single SMS
        await client.sms.send({
            "sender": "MYSHOP",
            "phoneNumber": "255712345678",
            "message": "Your order is ready for pickup.",
        })

        # Bulk SMS
        await client.sms.send_bulk({
            "sender": "MYSHOP",
            "phoneNumber": ["255712345678", "255754321000"],
            "message": "Happy holidays from MYSHOP!",
        })

asyncio.run(main())
```

## Next Steps

- [Payments](./payments.md) -- collect money and share payment links
- [Webhooks](./webhooks.md) -- trigger SMS from payment events
- [Error Handling](./error-handling.md) -- handle SMS delivery errors
