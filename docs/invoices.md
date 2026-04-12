# Invoices

Invoices let you bill customers for goods and services, track payment status, and maintain a complete billing history. Each invoice contains line items, optional tax calculations, and progresses through a clear lifecycle.

## Creating an Invoice

```python
import os
from malipopay import MaliPoPay

client = MaliPoPay(os.environ["MALIPOPAY_API_KEY"])

invoice = client.invoices.create({
    "customer": "64a1b2c3d4e5f6a7b8c9d0e1",  # Customer ID
    "items": [
        {
            "description": "Website Development",
            "quantity": 1,
            "unitPrice": 2000000,   # TZS 2,000,000
        },
        {
            "description": "Hosting - 12 months",
            "quantity": 12,
            "unitPrice": 50000,     # TZS 50,000 per month
        },
    ],
    "dueDate": "2024-03-15",
    "currency": "TZS",
    "notes": "Payment due within 30 days. Thank you for your business.",
})

print(invoice["_id"])        # "65b2c3d4..."
print(invoice["reference"])  # "INV-0001"
print(invoice["subtotal"])   # 2600000
print(invoice["total"])      # 2600000
print(invoice["status"])     # "DRAFT"
```

### Invoice Items

Each item requires:

| Field         | Type   | Description                                   |
| ------------- | ------ | --------------------------------------------- |
| `description` | `str`  | What the line item is for                     |
| `quantity`    | `int`  | Number of units                               |
| `unitPrice`   | `int`  | Price per unit in the invoice currency         |
| `amount`      | `int`  | (Optional) Pre-calculated total for this item |

If you omit `amount`, MaliPoPay calculates it as `quantity * unitPrice`.

### Tax Calculation

Set `taxRate` as a percentage to automatically calculate tax:

```python
invoice = client.invoices.create({
    "customer": "64a1b2c3d4e5f6a7b8c9d0e1",
    "items": [
        {"description": "Consulting Services", "quantity": 10, "unitPrice": 150000},
    ],
    "dueDate": "2024-04-01",
    "currency": "TZS",
    "taxRate": 18,  # 18% VAT
})

print(invoice["subtotal"])  # 1500000
print(invoice["tax"])       # 270000   (18% of 1,500,000)
print(invoice["total"])     # 1770000
```

## Invoice Statuses

Invoices progress through the following lifecycle:

```
DRAFT --> SENT --> PAID
  |                 ^
  |                 |
  v                 |
CANCELLED       (payment recorded)

SENT --> OVERDUE (past due date, unpaid)
```

| Status      | Meaning                                                |
| ----------- | ------------------------------------------------------ |
| `DRAFT`     | Newly created, not yet sent to the customer            |
| `SENT`      | Approved and sent to the customer, awaiting payment    |
| `PAID`      | Fully paid                                             |
| `OVERDUE`   | Past the due date and still unpaid                     |
| `CANCELLED` | Cancelled, no longer collectible                       |

## Approving a Draft Invoice

New invoices start in `DRAFT` status. Approve them to move to `SENT`:

```python
client.invoices.approve_draft({"invoiceId": "65b2c3d4..."})
```

After approval, the invoice becomes active and counts toward your outstanding receivables.

## Recording Payments Against Invoices

When you receive payment (via MaliPoPay collection, bank transfer, cash, etc.), record it against the invoice:

```python
client.invoices.record_payment({
    "invoiceId": "65b2c3d4...",
    "amount": 1770000,
    "reference": "MPP-abc123",
    "method": "MOBILE_MONEY",
})
```

### Partial Payments

You can record partial payments. The invoice remains in `SENT` status until the total amount is covered:

```python
# First partial payment
client.invoices.record_payment({
    "invoiceId": "65b2c3d4...",
    "amount": 1000000,
    "reference": "MPP-first",
    "method": "MOBILE_MONEY",
})

# Second payment -- completes the invoice
client.invoices.record_payment({
    "invoiceId": "65b2c3d4...",
    "amount": 770000,
    "reference": "MPP-second",
    "method": "MOBILE_MONEY",
})
# Invoice status is now "PAID"
```

## Listing and Retrieving Invoices

### List All Invoices

```python
invoices = client.invoices.list()
```

### List with Filters

```python
overdue = client.invoices.list({"status": "OVERDUE", "page": 1, "limit": 20})
```

### Get by ID

```python
invoice = client.invoices.get("65b2c3d4...")
```

### Get by Invoice Number

```python
invoice = client.invoices.get_by_number("INV-0042")
```

## Complete Invoice Workflow

A full example from customer creation to payment recording:

```python
import os
from malipopay import MaliPoPay

client = MaliPoPay(os.environ["MALIPOPAY_API_KEY"])

# 1. Create or find the customer
customer = client.customers.create({
    "firstname": "Baraka",
    "lastname": "Enterprises",
    "phoneNumber": "255222987654",
    "email": "accounts@baraka.co.tz",
    "type": "BUSINESS",
})

# 2. Create the invoice
invoice = client.invoices.create({
    "customer": customer["_id"],
    "items": [
        {"description": "Office Supplies - Bulk Order", "quantity": 50, "unitPrice": 15000},
        {"description": "Delivery", "quantity": 1, "unitPrice": 25000},
    ],
    "dueDate": "2024-02-28",
    "currency": "TZS",
    "taxRate": 18,
})

# 3. Approve the draft
client.invoices.approve_draft({"invoiceId": invoice["_id"]})

# 4. Collect payment via mobile money
payment = client.payments.collect({
    "description": f"Invoice {invoice['reference']}",
    "amount": invoice["total"],
    "phoneNumber": customer["phoneNumber"],
    "reference": invoice["reference"],
})

# 5. After webhook confirms payment, record it on the invoice
# (This would happen in your webhook handler)
client.invoices.record_payment({
    "invoiceId": invoice["_id"],
    "amount": invoice["total"],
    "reference": payment["reference"],
    "method": "MOBILE_MONEY",
})
```

## Async Examples

```python
import asyncio
from malipopay import AsyncMaliPoPay

async def main():
    async with AsyncMaliPoPay(os.environ["MALIPOPAY_API_KEY"]) as client:
        invoice = await client.invoices.create({
            "customer": "64a1b2c3d4e5f6a7b8c9d0e1",
            "items": [
                {"description": "Design work", "quantity": 1, "unitPrice": 350000},
            ],
            "dueDate": "2024-05-01",
            "currency": "TZS",
        })

        await client.invoices.approve_draft({"invoiceId": invoice["_id"]})
        print(f"Invoice {invoice['reference']} sent")

asyncio.run(main())
```

## Next Steps

- [Customers](./customers.md) -- manage customer records
- [Payments](./payments.md) -- collect and disburse payments
- [Webhooks](./webhooks.md) -- get notified when invoice payments complete
