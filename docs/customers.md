# Customers

Customers represent the people or businesses you transact with. Creating a customer record before initiating payments or invoices gives you better tracking, reporting, and a cleaner audit trail.

## Creating a Customer

```python
import os
from malipopay import Malipopay

client = Malipopay(os.environ["MALIPOPAY_API_KEY"])

customer = client.customers.create({
    "firstname": "Amina",
    "lastname": "Mwakasege",
    "phoneNumber": "255712345678",
    "email": "amina@example.com",
    "type": "INDIVIDUAL",
})

print(customer["_id"])          # "64a1b2c3d4e5..."
print(customer["phoneNumber"])  # "255712345678"
```

### Required Fields

| Field         | Type   | Description                                    |
| ------------- | ------ | ---------------------------------------------- |
| `firstname`   | `str`  | Customer's first name                          |
| `lastname`    | `str`  | Customer's last name                           |
| `phoneNumber` | `str`  | Phone number in international format (2557...) |

### Optional Fields

| Field     | Type                           | Description                            |
| --------- | ------------------------------ | -------------------------------------- |
| `email`   | `str`                          | Customer email address                 |
| `type`    | `"INDIVIDUAL"` or `"BUSINESS"` | Customer type (defaults to INDIVIDUAL) |
| `address` | `dict`                         | Free-form address object               |

### Business Customers

For business customers, use the `"BUSINESS"` type:

```python
business = client.customers.create({
    "firstname": "Karibu",
    "lastname": "Electronics Ltd",
    "phoneNumber": "255222123456",
    "email": "accounts@karibu.co.tz",
    "type": "BUSINESS",
    "address": {
        "street": "Samora Avenue",
        "city": "Dar es Salaam",
        "region": "Dar es Salaam",
        "country": "TZ",
    },
})
```

## Searching and Listing Customers

### List All Customers

```python
customers = client.customers.list()
```

### List with Pagination

```python
page = client.customers.list({"page": 1, "limit": 25})
```

### Search by Name, Phone, or Email

```python
results = client.customers.search({
    "query": "Amina",
    "page": 1,
    "limit": 10,
})
```

## Looking Up a Specific Customer

The SDK provides three ways to fetch a single customer, depending on what identifier you have.

### By Internal ID

```python
customer = client.customers.get("64a1b2c3d4e5f6a7b8c9d0e1")
```

### By Customer Number

Each customer is assigned an auto-generated customer number by Malipopay:

```python
customer = client.customers.get_by_number("CUST-00042")
```

### By Phone Number

This is the most common lookup in payment flows -- find a customer by their phone number:

```python
customer = client.customers.get_by_phone("255712345678")
```

This is useful when a payment comes in and you want to match it to an existing customer record.

## Customer Verification

Verify a customer's phone number to check whether it is registered and active on the mobile money network:

```python
verified = client.customers.verify("255712345678")
print(verified)  # Customer details if the number is registered
```

> **Use case:** Before initiating a large disbursement, verify the recipient's phone number to reduce failed payouts.

## Best Practices

### Create Customers Before Invoicing

Always create a customer record before creating an invoice. Invoices reference customers by their ID:

```python
from malipopay import NotFoundError

# 1. Try to find existing customer, create if not found
try:
    customer = client.customers.get_by_phone("255712345678")
except NotFoundError:
    customer = client.customers.create({
        "firstname": "Juma",
        "lastname": "Bakari",
        "phoneNumber": "255712345678",
    })

# 2. Create the invoice referencing the customer
invoice = client.invoices.create({
    "customer": customer["_id"],
    "items": [{"description": "Consulting - January", "quantity": 1, "unitPrice": 500000}],
    "dueDate": "2024-02-15",
    "currency": "TZS",
})
```

### Normalize Phone Numbers

Always store and submit phone numbers in international format without the `+` prefix:

```python
import re


def normalize_phone(phone: str) -> str:
    # Remove spaces, dashes, and parentheses
    cleaned = re.sub(r"[\s\-()]", "", phone)

    # Convert local format to international
    if cleaned.startswith("0"):
        cleaned = "255" + cleaned[1:]

    # Remove + prefix if present
    if cleaned.startswith("+"):
        cleaned = cleaned[1:]

    return cleaned


# "0712 345 678" -> "255712345678"
# "+255712345678" -> "255712345678"
```

### Deduplicate by Phone Number

Before creating a new customer, check if one already exists:

```python
from malipopay import NotFoundError


def get_or_create_customer(client, data):
    try:
        return client.customers.get_by_phone(data["phoneNumber"])
    except NotFoundError:
        return client.customers.create(data)
```

## Async Examples

All customer methods are available on `AsyncMalipopay`:

```python
import asyncio
from malipopay import AsyncMalipopay

async def main():
    async with AsyncMalipopay(os.environ["MALIPOPAY_API_KEY"]) as client:
        customer = await client.customers.create({
            "firstname": "Baraka",
            "lastname": "Mwinyi",
            "phoneNumber": "255687654321",
        })

        found = await client.customers.get_by_phone("255687654321")
        print(found["_id"])

asyncio.run(main())
```

## Next Steps

- [Invoices](./invoices.md) -- create invoices for your customers
- [Payments](./payments.md) -- collect payments from customers
