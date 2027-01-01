# Payments

Collect money from a customer's phone, share a payment link, and follow a payment until it is paid. Amounts are whole shillings: `15000` is TZS 15,000.

The SDK's calls that pay money out are not open to API keys yet. See [Calls that need a dashboard sign-in](#calls-that-need-a-dashboard-sign-in).

## Collect from a phone

Malipopay sends a prompt to the customer's phone, and the customer confirms it with their PIN. The network is worked out from the phone number, so you do not send it.

```python
import os

from malipopay import Malipopay

client = Malipopay(os.environ["MALIPOPAY_API_KEY"])

payment = client.payments.collect({
    "description": "Order #5678",
    "amount": 45000,
    "phoneNumber": "255712345678",
    "reference": "ORDER-5678",  # your own, so you can find the payment again
})

print(payment["reference"])  # the payment's number at Malipopay
print(payment["status"])  # still open: the customer has not confirmed yet
```

| Field | |
| --- | --- |
| `amount` | Needed. A number |
| `phoneNumber` | Needed. Like `255712345678`, without a `+` |
| `description` | What the payment is for |
| `reference` | Your own reference. It comes back as `customerReference` |
| `amountType` | `FULL`, `FIXED` or `FLEXIBLE` |

Your `reference` is a label. Two payments with the same one are two payments.

## Is it paid?

The payment is still open when the call returns. Wait for the [webhook](./webhooks.md): it arrives when the payment is paid or has failed. You can also ask:

```python
found = client.payments.verify("ML00001")
print(found["status"])
```

The statuses:

| Status | Meaning |
| ------ | ------- |
| `SUCCESSFUL`, `PAID` | The money arrived |
| `PARTIAL` | Part of the amount arrived, the rest can still be paid |
| `PENDING`, `PROCESSING`, `PROCESSED`, `APPROVED` | Still open: the customer can still pay, or the payout is on its way |
| `AWAITING_APPROVAL` | Waiting for someone in your business to approve it |
| `SUSPENDED` | Paused by your business |
| `FAILED`, `REJECTED`, `CUSTOMER_REJECTED`, `CANCELLED`, `EXPIRED` | Closed without payment |

Treat a status you do not know as still open, and do not collect again because of it.

### Wait for the answer in your own code

Useful in a script or a test. In your shop, use the webhook.

```python
import time

CLOSED = {"FAILED", "REJECTED", "CUSTOMER_REJECTED", "CANCELLED", "EXPIRED"}

def wait_for_payment(client, reference, timeout=120, interval=5):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        status = client.payments.verify(reference)["status"]
        if status in ("SUCCESSFUL", "PAID"):
            return "paid"
        if status in CLOSED:
            return "not paid"
        time.sleep(interval)
    return "still open"  # the customer can still pay: keep checking, do not collect again

print(wait_for_payment(client, "ML00001"))
```

**A payment that is still open is not a failed one.** The customer can still pay, so keep checking and do not collect again. The same goes for a timeout or a `504`: look for the payment by your own reference first. See [Error handling](./error-handling.md).

## Payment links

A link to a page where the customer pays. Send it by SMS, WhatsApp or email.

```python
link = client.payments.create_link({
    "amount": 50000,
    "phoneNumber": "255712345678",  # the customer's number, needed
    "description": "Annual membership",
    "reference": "MEMBER-0042",
})

print(link["link"])  # the address to send
```

It takes the same fields as a collection.

## Send the prompt again

For a collection that has failed, for example because the customer was too late. **Check its status first:** a payment that is still open can still be paid, and a second prompt can make the customer pay twice.

```python
client.payments.retry("ML00001")
```

## Find payments

```python
payment = client.payments.get("ML00001")
print(payment["status"])
```

```python
# By the reference you sent when you made the payment
found = client.payments.search({"customerReference": "ORDER-5678"})

# The paid ones of January, page 2
january = client.payments.list({
    "status": "SUCCESSFUL",
    "dateFrom": "2027-01-01",
    "dateTo": "2027-01-31",  # this day is included
    "page": 2,
    "limit": 50,
})
for payment in january["docs"]:
    print(payment["reference"], payment["status"])
```

`list` and `search` filter on `status`, `mode` (`CHARGE` or `PAYOUT`), `customerReference`, `reference`, `phone`, `fullName`, `network`, `dateFrom` and `dateTo`.

## Calls that need a dashboard sign-in

These calls are in the SDK, but the server answers an API key with an error. They need a dashboard sign-in and are not open to API keys yet. Use the [dashboard](https://pay.malipopay.co.tz) for now.

| Call | What it does |
| --- | --- |
| `payments.disburse` | Send money out |
| `payments.approve` | Approve a payout |
| `payments.confirm_approval` | Confirm an approval with its code |
| `payments.dashboard` | Totals for the dashboard |
| `payments.report` | The payment report |

A payout you make in the dashboard does send its [webhook](./webhooks.md), so your system can follow it.

## Next

- [Webhooks](./webhooks.md): hear it the moment a payment is paid
- [Invoices](./invoices.md): bill a customer
- [Error handling](./error-handling.md): what to do when there is no clear answer
