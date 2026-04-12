# Error Handling

The MaliPoPay SDK uses a typed exception hierarchy so you can catch specific problems and respond appropriately -- whether that means retrying the request, showing a message to the user, or alerting your team.

## Exception Hierarchy

All SDK exceptions inherit from `MaliPoPayError`, which inherits from Python's built-in `Exception`:

```
Exception
  └── MaliPoPayError            (base class for all SDK errors)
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
| `code`        | `int` or `None` | MaliPoPay-specific error code              |
| `details`     | `str` or `None` | Additional context from the API            |

## Catching Specific Exceptions

Import the exception classes you need and use `try/except`:

```python
import os
from malipopay import (
    MaliPoPay,
    MaliPoPayError,
    AuthenticationError,
    PermissionError,
    NotFoundError,
    ValidationError,
    RateLimitError,
    ApiError,
    ConnectionError,
)

client = MaliPoPay(os.environ["MALIPOPAY_API_KEY"])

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
    # 5xx -- Server-side issue
    print(f"Server error ({e.status_code}): {e.message}")

except ConnectionError as e:
    # Network failure, DNS error, or timeout
    print(f"Cannot reach MaliPoPay API: {e.message}")

except MaliPoPayError as e:
    # Catch-all for any other SDK error
    print(f"MaliPoPay error: {e.message}")
```

## Retry Strategies

The SDK automatically retries on `429` and `5xx` errors (up to the configured `retries` count, default 2). If you need custom retry logic, here are patterns for each retryable error.

### Retrying Rate Limit Errors

`RateLimitError` includes a `retry_after` attribute (in seconds) from the `Retry-After` header:

```python
import time


def collect_with_retry(client, params, max_attempts=3):
    for attempt in range(max_attempts):
        try:
            return client.payments.collect(params)
        except RateLimitError as e:
            if attempt < max_attempts - 1:
                wait = e.retry_after or 5
                print(f"Rate limited. Waiting {wait}s before retry...")
                time.sleep(wait)
            else:
                raise
```

### Retrying Server Errors

For `ApiError` (5xx), use exponential backoff:

```python
import time


def collect_with_backoff(client, params, max_attempts=3):
    for attempt in range(max_attempts):
        try:
            return client.payments.collect(params)
        except ApiError as e:
            if attempt < max_attempts - 1:
                delay = min(1.0 * (2 ** attempt), 10.0)
                print(f"Server error ({e.status_code}). Retrying in {delay}s...")
                time.sleep(delay)
            else:
                raise
```

### Async Retry

```python
import asyncio
from malipopay import AsyncMaliPoPay, RateLimitError


async def collect_with_retry(client, params, max_attempts=3):
    for attempt in range(max_attempts):
        try:
            return await client.payments.collect(params)
        except RateLimitError as e:
            if attempt < max_attempts - 1:
                wait = e.retry_after or 5
                await asyncio.sleep(wait)
            else:
                raise
```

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
        logger.error("MaliPoPay ALERT: %s", entry)
    else:
        logger.warning("MaliPoPay: %s", entry)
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
| `ApiError: Internal server error` | Transient server issue | Retry with backoff. If persistent, contact support. |
| `ConnectionError: Request timed out` | Slow network or API unreachable | Check your network. Increase `timeout`. Retry. |

## Error Handling in Flask

```python
from flask import Flask, request, jsonify
from malipopay import MaliPoPay, ValidationError, RateLimitError, MaliPoPayError

app = Flask(__name__)
client = MaliPoPay(os.environ["MALIPOPAY_API_KEY"])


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

    except MaliPoPayError as e:
        logger.error("Payment error: %s", e)
        return jsonify({"error": "Payment service error. Please try again."}), 502
```

## Next Steps

- [Webhooks](./webhooks.md) -- handle errors in webhook processing
- [Configuration](./configuration.md) -- tune timeout and retry settings
- [Payments](./payments.md) -- payment flows that may raise errors
