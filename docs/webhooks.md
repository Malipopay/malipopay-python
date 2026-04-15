# Webhooks

When you initiate a mobile money collection, the payment does not complete immediately. The customer has to confirm the transaction on their handset, which can take seconds or minutes. Webhooks solve this by pushing real-time notifications to your server as soon as a payment completes, fails, or changes state.

## How It Works

1. You register a webhook URL in your Malipopay dashboard.
2. When an event occurs (payment completed, invoice paid, etc.), Malipopay sends an HTTP POST to your URL with a JSON payload.
3. Your server verifies the signature, processes the event, and responds with a `200` status.

## Setting Up Your Webhook URL

1. Log in to [app.malipopay.co.tz](https://app.malipopay.co.tz).
2. Navigate to **Settings > Webhooks**.
3. Click **Add Endpoint** and enter your HTTPS URL.
4. Copy the **Webhook Secret** -- you will need it to verify signatures.
5. Select which event types you want to receive, or choose "All events."

## Signature Verification

Every webhook request includes an `x-malipopay-signature` header containing an HMAC-SHA256 signature of the request body. **Always verify this signature before processing the event.** Without verification, an attacker could send fake payment confirmations to your endpoint.

The SDK provides two verification methods:

- `webhooks.verify(payload, signature)` -- returns `True` or `False`
- `webhooks.construct_event(payload, signature)` -- verifies and parses in one step, raises `MalipopayError` on failure

## Flask Example

```python
import os
from flask import Flask, request, jsonify
from malipopay import Malipopay, MalipopayError

app = Flask(__name__)

client = Malipopay(
    os.environ["MALIPOPAY_API_KEY"],
    webhook_secret=os.environ["MALIPOPAY_WEBHOOK_SECRET"],
)


@app.route("/webhooks/malipopay", methods=["POST"])
def handle_webhook():
    # 1. Get the raw body and signature
    payload = request.get_data()
    signature = request.headers.get("x-malipopay-signature", "")

    # 2. Verify and parse
    try:
        event = client.webhooks.construct_event(payload, signature)
    except MalipopayError as e:
        print(f"Webhook verification failed: {e}")
        return jsonify({"error": "Invalid signature"}), 400

    # 3. Respond 200 immediately
    print(f"Received event: {event['type']}, ref: {event.get('reference')}")

    # 4. Process the event
    handle_event(event)

    return jsonify({"received": True}), 200


def handle_event(event):
    event_type = event["type"]
    data = event["data"]

    if event_type == "payment.completed":
        # Update order status in your database
        update_order(event["reference"], status="paid", amount=data["amount"])

    elif event_type == "payment.failed":
        update_order(event["reference"], status="failed")

    elif event_type == "collection.completed":
        credit_merchant_account(event["reference"], data)

    elif event_type == "disbursement.completed":
        mark_payout_complete(event["reference"])

    elif event_type == "disbursement.failed":
        queue_payout_retry(event["reference"])

    elif event_type == "invoice.paid":
        close_invoice(data["invoiceId"])

    elif event_type == "invoice.overdue":
        send_payment_reminder(data["invoiceId"])

    else:
        print(f"Unhandled event type: {event_type}")


if __name__ == "__main__":
    app.run(port=3000)
```

## Django Example

```python
# views.py
import json
import os

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from malipopay import Malipopay, MalipopayError

client = Malipopay(
    os.environ["MALIPOPAY_API_KEY"],
    webhook_secret=os.environ["MALIPOPAY_WEBHOOK_SECRET"],
)


@csrf_exempt
@require_POST
def malipopay_webhook(request):
    # 1. Get the raw body and signature
    payload = request.body
    signature = request.headers.get("X-Malipopay-Signature", "")

    # 2. Verify and parse
    try:
        event = client.webhooks.construct_event(payload, signature)
    except MalipopayError as e:
        return JsonResponse({"error": "Invalid signature"}, status=400)

    # 3. Process the event
    event_type = event["type"]
    reference = event.get("reference")

    if event_type == "payment.completed":
        from orders.models import Order
        Order.objects.filter(payment_reference=reference).update(status="paid")

    elif event_type == "payment.failed":
        from orders.models import Order
        Order.objects.filter(payment_reference=reference).update(status="failed")

    elif event_type == "invoice.paid":
        from invoices.models import Invoice
        Invoice.objects.filter(malipopay_id=event["data"]["invoiceId"]).update(status="paid")

    return JsonResponse({"received": True})
```

```python
# urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("webhooks/malipopay/", views.malipopay_webhook),
]
```

## FastAPI Example (Async)

```python
import os
from fastapi import FastAPI, Request, HTTPException
from malipopay import Malipopay, MalipopayError

app = FastAPI()

client = Malipopay(
    os.environ["MALIPOPAY_API_KEY"],
    webhook_secret=os.environ["MALIPOPAY_WEBHOOK_SECRET"],
)


@app.post("/webhooks/malipopay")
async def handle_webhook(request: Request):
    payload = await request.body()
    signature = request.headers.get("x-malipopay-signature", "")

    try:
        event = client.webhooks.construct_event(payload, signature)
    except MalipopayError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    # Process the event
    if event["type"] == "payment.completed":
        await process_payment_success(event["reference"], event["data"])

    return {"received": True}
```

## Event Types

| Event Type                 | Trigger                                       |
| -------------------------- | --------------------------------------------- |
| `payment.completed`        | A payment (collection or disbursement) succeeds |
| `payment.failed`           | A payment fails (timeout, rejected, insufficient funds) |
| `collection.completed`     | A mobile money collection succeeds             |
| `collection.failed`        | A mobile money collection fails                |
| `disbursement.completed`   | A disbursement to mobile/bank succeeds         |
| `disbursement.failed`      | A disbursement fails                           |
| `invoice.paid`             | An invoice is fully paid                       |
| `invoice.overdue`          | An invoice passes its due date without payment |

### Event Payload Structure

```json
{
  "type": "payment.completed",
  "reference": "MPP-abc123def456",
  "timestamp": "2024-06-15T10:30:00.000Z",
  "data": {
    "amount": 45000,
    "currency": "TZS",
    "phoneNumber": "255712345678",
    "status": "COMPLETED",
    "provider": "MPESA",
    "description": "Order #5678 - 2x Kilimanjaro T-Shirts"
  }
}
```

## Best Practices

### Respond 200 Immediately

Malipopay expects a `200` response within 15 seconds. If your endpoint does not respond in time, the delivery is considered failed and will be retried. Do your heavy processing **after** sending the response.

### Idempotency

Malipopay may deliver the same event more than once (due to retries or network issues). Use the `reference` field as an idempotency key:

```python
def handle_payment_completed(reference, data):
    # Check if already processed
    order = db.orders.find_by_reference(reference)
    if order and order.status == "paid":
        return  # Already handled, skip

    db.orders.update(reference, status="paid", amount=data["amount"])
    send_receipt_email(order.customer_email, reference)
```

### Always Verify Signatures

Never skip signature verification, even in development. The `construct_event` method handles this for you -- do not parse the JSON body directly without verifying first.

### Handle Unknown Event Types

New event types may be added in the future. Always include an `else` branch that logs the event without crashing.

## Testing Webhooks Locally

1. Start your local server.
2. Use a tunneling tool to expose it:
   ```bash
   ngrok http 3000
   ```
3. Copy the ngrok URL into your Malipopay dashboard webhook settings.
4. Initiate a test collection in UAT:
   ```python
   client = Malipopay(os.environ["MALIPOPAY_API_KEY"], environment="uat")
   client.payments.collect({
       "description": "Webhook test",
       "amount": 1000,
       "phoneNumber": "255712345678",
   })
   ```
5. The UAT environment simulates the customer confirming the payment and sends a webhook to your ngrok URL.

## Next Steps

- [Payments](./payments.md) -- initiate collections and disbursements
- [Error Handling](./error-handling.md) -- handle API errors in your webhook handler
- [Configuration](./configuration.md) -- configure the webhook secret in the SDK
