# Error Handling

The Malipopay SDK uses a typed exception hierarchy so you can catch specific problems and respond appropriately -- whether that means retrying the request, showing a message to the user, or alerting your team.

## Exception Hierarchy

All SDK exceptions inherit from `MalipopayError`, which inherits from Python's built-in `Exception`:

```
Exception
  └── MalipopayError            (base class for all SDK errors)
        ├── AuthenticationError  (401 -- invalid or missing API key)
        ├── PermissionError      (403 -- key lacks required permissions)
        ├── NotFoundError        (404 -- resource does not exist)
        ├── ValidationError      (422 -- invalid request parameters)
        ├── RateLimitError       (429 -- too many requests)
        ├── ApiError             (5xx -- server-side errors)
        └── ConnectionError      (network failure, timeout)
```

Every exception has these attributes:

| Attribute     | Type            | Description                                |
| ------------- | --------------- | ------------------------------------------ |
| `message`     | `str`           | Human-readable error description           |
| `status_code` | `int` or `None` | HTTP status code (if applicable)           |
| `code`        | `int` or `None` | Malipopay-specific error code              |
| `details`     | `str` or `None` | Additional context from the API            |

## Catching Specific Exceptions

Import the exception classes you need and use `try/except`:

```python
import os
from malipopay import (
    Malipopay,
    MalipopayError,
    AuthenticationError,
    PermissionError,
    NotFoundError,
    ValidationError,
    RateLimitError,
    ApiError,
    ConnectionError,
)

client = Malipopay(os.environ["MALIPOPAY_API_KEY"])

try:
    payment = client.payments.collect({
        "description": "Order #1234",
        "amount": 45000,
        "phoneNumber": "255712345678",
    })

except AuthenticationError:
    # 401 -- Your API key is invalid or expired
    print("Bad API key. Check MALIPOPAY_API_KEY in your environment.")

except PermissionError:
    # 403 -- Key is valid but lacks permission for this operation
    print("Your API key cannot perform this action.")

except NotFoundError:
    # 404 -- The resource does not exist
    print("Payment or customer not found.")

except ValidationError as e:
    # 422 -- Bad request data
    print(f"Invalid parameters: {e.message}")
    if e.fields:
        for field, msg in e.fields.items():
            print(f"  {field}: {msg}")

except RateLimitError as e:
    # 429 -- Too many requests
    print(f"Rate limited. Retry after {e.retry_after or 'a few'} seconds.")

except ApiError as e:
    # 5xx -- Server-side issue. The payment may exist: check before sending again
    print(f"Server error ({e.status_code}): {e.message}")

except ConnectionError as e:
    # Network failure or timeout. The payment may exist: check before sending again
    print(f"Cannot reach Malipopay API: {e.message}")

except MalipopayError as e:
    # Catch-all for any other SDK error
    print(f"Malipopay error: {e.message}")
```

## When a Payment Call Gets No Clear Answer

A `ConnectionError` (timeout or lost connection) or an `ApiError` (5xx, such as a `504`) means "not known". It does not mean that the payment failed: Malipopay may have created it and sent the prompt. Read the payment by its reference, and never send it again:

```python
# Your own reference, saved before you call. It is how you find the payment again.
reference = "ORDER-5678"

try:
    client.payments.collect({
        "reference": reference,
        "description": "Order #5678",
        "amount": 45000,
        "phoneNumber": "255712345678",
    })
except (ConnectionError, ApiError):
    # No clear answer. Look it up.
    found = client.payments.search({"customerReference": reference})
    # A payment is there (found["docs"] is not empty): follow its status. Do not collect again.
    # Nothing is there yet: look again in a few minutes. Do not send it again.
```

`ConnectionError` here is the one you import from `malipopay`, not the Python built-in.

Two things make this work:

- **Send your own `reference` with every payment**, unique for each order, and save it before the call. Malipopay stores it as `customerReference`. It is a label for finding the payment; it does not stop a second one.
- **Check the status before you act.** A payment that is still pending can be paid at any moment.

If nothing has appeared after 10 minutes, let a person check the payments in your dashboard before anyone starts a new one.

For a payout, look at its status before you approve or send it again.

## What the SDK Repeats by Itself

Reads are repeated up to 2 times after a `429`, a `5xx` or a timeout. Calls that create, send or change something are always sent once. [`retries`](./configuration.md#retries) changes the number for reads only. The async client works the same way.

### Rate Limits

`RateLimitError` has a `retry_after` attribute in seconds, from the `Retry-After` header. The limit refuses a request before any payment is made, so after that wait you can send a collection again:

```python
except RateLimitError as e:
    wait = e.retry_after or 60
    # Put the order back in your queue and send it after `wait` seconds.
```

On `payments.retry`, a 429 means a prompt is already on its way. Wait for its result.

### Do NOT Retry These

- **AuthenticationError** -- your key is wrong. Fix it, don't retry.
- **PermissionError** -- your key lacks access. Contact support or use a different key.
- **ValidationError** -- your request data is invalid. Fix the parameters.
- **NotFoundError** -- the resource does not exist. Check the ID or reference.

## Logging Errors

When logging SDK errors, include the status code and additional details:

```python
import logging

logger = logging.getLogger("malipopay")


def log_malipopay_error(error):
    entry = {
        "error_type": type(error).__name__,
        "message": error.message,
        "status_code": error.status_code,
        "code": error.code,
        "details": error.details,
    }

    if isinstance(error, (ApiError, ConnectionError)):
        logger.error("Malipopay ALERT: %s", entry)
    else:
        logger.warning("Malipopay: %s", entry)
```

## Common Errors and Solutions

| Error | Typical Cause | Solution |
| ----- | ------------- | -------- |
| `AuthenticationError: Invalid API key` | Wrong key, expired key, or missing env var | Generate a new key at Settings > API Keys. Check your `.env` file. |
| `ValidationError: phoneNumber is required` | Missing `phoneNumber` in collection request | Pass `phoneNumber` in the format `255xxxxxxxxx` (12 digits). |
| `ValidationError: Invalid phone number` | Phone in wrong format (e.g., `0712345678`) | Use international format without `+`: `255712345678`. |
| `ValidationError: amount must be greater than 0` | Amount is zero, negative, or not a number | Pass a positive integer in TZS (e.g., `15000`). |
| `NotFoundError: Resource not found` | Wrong payment reference or customer ID | Verify the reference exists. Check for typos. |
| `RateLimitError: Rate limit exceeded` | Too many API calls in a short window | Wait for `retry_after` seconds. Consider batching requests. |
| `ApiError: Internal server error` | Transient server issue | For a payment, check its status by reference first. If it persists, contact support. |
| `ConnectionError: Request timed out` | Slow network or API unreachable | For a payment, check its status by reference first. Then check your network, or increase `timeout`. |

## Error Handling in Flask

```python
from flask import Flask, request, jsonify
from malipopay import Malipopay, ValidationError, RateLimitError, MalipopayError

app = Flask(__name__)
client = Malipopay(os.environ["MALIPOPAY_API_KEY"])


@app.route("/checkout", methods=["POST"])
def checkout():
    data = request.json
    try:
        payment = client.payments.collect({
            "description": f"Order {data['orderId']}",
            "amount": data["amount"],
            "phoneNumber": data["phone"],
        })
        return jsonify({"reference": payment["reference"], "status": payment["status"]})

    except ValidationError as e:
        return jsonify({"error": e.message, "fields": e.fields}), 422

    except RateLimitError as e:
        return jsonify({
            "error": "Too many requests. Please try again shortly.",
            "retryAfter": e.retry_after,
        }), 429

    except MalipopayError as e:
        logger.error("Payment error: %s", e)
        # Do not ask the customer to pay again yet: the payment may exist.
        return jsonify({"error": "We are checking your payment. Please wait."}), 502
```

## Next Steps

- [Webhooks](./webhooks.md) -- handle errors in webhook processing
- [Configuration](./configuration.md) -- set the timeout, and what is repeated
- [Payments](./payments.md) -- payment flows that may raise errors
