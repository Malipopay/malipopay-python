# Webhooks

When you initiate a mobile money collection, the payment does not complete immediately. The customer has to confirm the transaction on their handset, which can take seconds or minutes. Webhooks solve this by pushing real-time notifications to your server as soon as a payment completes, fails, or changes state.

## How It Works

1. You register a webhook URL in your Malipopay dashboard.
2. When an event occurs (payment confirmed, invoice paid, etc.), Malipopay sends an HTTP POST to your URL with a JSON payload.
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

**Use the body exactly as it arrived.** The signature is over those bytes. A body that was read into an object and written out again can differ in a space or in the order of the fields, and is then refused.

### When you change the webhook secret

If the old and the new secret work side by side for a time, every message carries two signatures:

| Header | Made with |
| --- | --- |
| `X-Malipopay-Signature` | the old secret |
| `X-Malipopay-Signature-New` | the new secret |

After that time there is only `X-Malipopay-Signature`, made with the new secret. The SDK checks the one header you hand it. To change over without losing a message, check `X-Malipopay-Signature` with the secret you have now. If it does not fit and the second header is there, check that one with the same secret. Refuse the message when neither fits.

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

    # 3. Act on it, and answer within 30 seconds
    print(f"Received event: {event['event']}, ref: {event['reference']}")

    handle_event(event)

    return jsonify({"received": True}), 200


def handle_event(event):
    name = event["event"]
    order = event["customerReference"]  # the reference you sent with the payment

    if name == "payment.confirmed":
        # Also comes for a part payment. paid_in_full is further down in this guide.
        if paid_in_full(event):
            print(f"Paid in full: {event['reference']} for {order}")  # mark the order as paid
        else:
            print(f"Not paid in full: {event['reference']}, {event['amount']}, {event['status']}")

    elif name == "payment.failed":
        print(f"{order}: not paid. {event['message']}")

    elif name == "payment.refunded":
        print(f"{order}: {event['amount']} refunded")

    elif name == "payout.confirmed":
        print(f"{order}: the payout arrived")

    elif name == "payout.failed":
        # Look at the payout before anyone sends it again.
        print(f"{order}: the payout failed. {event['message']}")

    else:
        print(f"Nothing to do for {name}")


if __name__ == "__main__":
    app.run(port=3000)
```

## Django Example

```python
# views.py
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
    except MalipopayError:
        return JsonResponse({"error": "Invalid signature"}, status=400)

    # 3. Act on it
    print(f"{event['event']} for {event['reference']}")

    if event["event"] == "payment.confirmed":
        # Also comes for a part payment. paid_in_full is further down in this guide.
        if paid_in_full(event):
            print(f"Paid in full: {event['reference']}")
            # Order.objects.filter(number=event["customerReference"]).update(status="paid")
        else:
            print(f"Not paid in full: {event['reference']}, {event['amount']}, {event['status']}")

    elif event["event"] == "payment.failed":
        # Order.objects.filter(number=event["customerReference"]).update(status="failed")
        pass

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

    # Act on it
    if event["event"] == "payment.confirmed":
        # Also comes for a part payment. paid_in_full is further down in this guide.
        if paid_in_full(event):
            print(f"Paid in full: {event['reference']}")
        else:
            print(f"Not paid in full: {event['reference']}, {event['amount']}, {event['status']}")

    return {"received": True}
```

## Event Types

The name is in `event`:

| Event | When |
| --- | --- |
| `payment.confirmed` | Money arrived. `status` is `SUCCESSFUL` or `PAID`, or `PARTIAL` when only part of the amount has arrived |
| `payment.failed` | A collection failed, was rejected, was cancelled or expired |
| `payment.refunded` | A collection was refunded or reversed, in whole or in part. `amount` is what went back: compare it with what was paid |
| `payout.approved` | A payout was approved. The money has not arrived yet |
| `payout.confirmed` | A payout arrived |
| `payout.failed` | A payout failed |
| `deposit.received` | You added money to your own wallet at a bank. It belongs to no order |
| `invoice.created`, `invoice.updated`, `invoice.paid`, `invoice.cancelled` | An invoice changed. The details are in `invoice` |
| `sms.delivered`, `sms.failed` | An SMS was delivered, or was not |

Nothing is sent while a payment is still waiting or being processed.

### What a message looks like

All fields are at the top level. There is no `data` field.

```json
{
  "timestamp": "20270101091530",
  "reference": "ML00001",
  "customerReference": "ORDER-1001",
  "amount": 45000,
  "merchantAccountId": "DUKA LA ASHA",
  "status": "SUCCESSFUL",
  "type": "CHARGE",
  "customer": {
    "firstname": "Asha",
    "lastname": "Juma",
    "phoneNumber": "255700000001",
    "mno": "Vodacom"
  },
  "transactionId": "MP270101000001",
  "payloadSignature": "de2e4295896f7563046781e041bf8b7ecfd8bbc6808f4366d832f43100e77317",
  "event": "payment.confirmed",
  "service": "Collection",
  "message": "The payment was received.",
  "code": 91000,
  "channel": "MOBILE",
  "collections": [
    {
      "channel": "MOBILE",
      "amount": 45000,
      "provider": "Vodacom"
    }
  ]
}
```

| Field | What it is |
| --- | --- |
| `event` | What happened. Use this to decide what to do |
| `reference` | Malipopay's reference for the payment |
| `customerReference` | Your own reference, when you sent one |
| `status` | The payment's status |
| `amount` | What has been paid so far, or what was sent or refunded. `0` when nothing was paid |
| `type` | The kind of payment, such as `CHARGE` (money in) or `PAYOUT` (money out). It is not the event |
| `message` | One sentence you can show to a person |
| `code` | The outcome as a number, the same for every network. `91051` means that the customer cancelled |
| `channel`, `collections` | Money in only: how it was paid |

### Is the order paid in full?

`payment.confirmed` also comes when only part of the amount has arrived. So check two things before you hand over anything: `status` is `SUCCESSFUL` or `PAID`, and `amount` is at least what the order costs.

```python
def paid_in_full(event):
    """True when the whole order is paid."""
    total = order_total(event["customerReference"])  # from your own records
    paid = event["status"] in ("SUCCESSFUL", "PAID")
    return paid and total is not None and event["amount"] >= total
```

`order_total` is your own function: what the order costs in your own records. Do not take the price from the message. `amount` is everything that has come in through Malipopay so far, not only the last part. If you also took cash for the order, it is not in `amount`: look at that order yourself.

### If you used version 1.1.0 or older

The old guide told you to read `event["type"]` and `event["data"]`, and to look for names such as `payment.completed`. Malipopay never sent those, so that code never saw a payment. Read `event["event"]` instead, and take `reference`, `amount` and `status` from the event itself.

## Best Practices

### Respond 200 Immediately

Malipopay waits 30 seconds for a `2xx` answer. Without one, it sends the same message again, up to 5 times in all: after 1 minute, 5 minutes, 15 minutes and 1 hour. If your work can take longer than that, put it in a queue and answer at once.

### Handle the Same Message Twice

The same message can arrive more than once. Look at what you already stored before you act. Use `reference`, `event` and `amount` together: one payment can be paid in parts, or confirmed and refunded later, and every message carries the same reference.

```python
def handle_once(event):
    key = f"{event['reference']}:{event['event']}:{event['amount']}"
    if db.webhooks.exists(key):
        return  # already done

    handle_event(event)
    db.webhooks.save(key)  # last: when the work fails, the message comes again
```

**Two copies can arrive at the same moment.** Then both find nothing stored. Take a lock on the `reference` while you handle a message, or write a unique key of `reference`, `event` and `amount` in the same database transaction as the change to the order.

**An old message can arrive late.** When a message comes again, it keeps the `timestamp` it was first made with, and that can be more than an hour ago. Store the `timestamp` of the last message you handled for each `reference`, and do not change the order for an older one. Otherwise a late `payment.confirmed` makes a refunded payment look paid.

### Always Verify Signatures

Never skip signature verification, even in development. The `construct_event` method handles this for you -- do not parse the JSON body directly without verifying first.

### Handle Unknown Event Types

New events may be added. The SDK hands them to you with their name in `event`, also when this version does not know them. Always include an `else` branch that logs the event without crashing.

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

- [Payments](./payments.md) -- collect money, and share payment links
- [Error Handling](./error-handling.md) -- handle API errors in your webhook handler
- [Configuration](./configuration.md) -- configure the webhook secret in the SDK
