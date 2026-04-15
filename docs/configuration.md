# Configuration

The `Malipopay` and `AsyncMalipopay` constructors accept an API key and keyword arguments for configuration. This guide covers every option and when to use it.

## Constructor Signature

```python
from malipopay import Malipopay

client = Malipopay(api_key, **options)
```

## All Options

| Option           | Type    | Default        | Description                                     |
| ---------------- | ------- | -------------- | ----------------------------------------------- |
| `api_key`        | `str`   | *(required)*   | Your Malipopay API key (1st positional argument) |
| `environment`    | `str`   | `"production"` | Which Malipopay environment to connect to       |
| `base_url`       | `str`   | *(auto)*       | Custom base URL (overrides environment)         |
| `timeout`        | `float` | `30.0`         | Request timeout in seconds                      |
| `retries`        | `int`   | `2`            | Number of automatic retries on 429/5xx errors   |
| `webhook_secret` | `str`   | `None`         | Secret for webhook signature verification       |

## api_key (Required)

Your API key authenticates every request to the Malipopay API. The key is sent in the `apiToken` header.

```python
client = Malipopay("mpk_live_xxxxxxxxxxxxxxxxxxxx")
```

**Best practice:** Never hardcode keys. Use environment variables:

```python
import os
client = Malipopay(os.environ["MALIPOPAY_API_KEY"])
```

Generate keys at [app.malipopay.co.tz](https://app.malipopay.co.tz) under **Settings > API Keys**. Use separate keys for production and UAT.

## environment

Controls which Malipopay server the SDK connects to:

| Value          | Base URL                              | Purpose                        |
| -------------- | ------------------------------------- | ------------------------------ |
| `"production"` | `https://core-prod.malipopay.co.tz`  | Live transactions, real money  |
| `"uat"`        | `https://core-uat.malipopay.co.tz`   | Testing, no real money moves   |

```python
# Development / testing
client = Malipopay(os.environ["MALIPOPAY_API_KEY"], environment="uat")

# Production (default -- can be omitted)
client = Malipopay(os.environ["MALIPOPAY_API_KEY"], environment="production")
```

A common pattern is to switch based on an environment variable:

```python
import os

env = "production" if os.environ.get("APP_ENV") == "production" else "uat"
client = Malipopay(os.environ["MALIPOPAY_API_KEY"], environment=env)
```

## base_url

Override the base URL entirely. This takes precedence over `environment`. Useful if Malipopay provides you with a custom endpoint or you are routing through a proxy.

```python
client = Malipopay(
    os.environ["MALIPOPAY_API_KEY"],
    base_url="https://custom-proxy.yourcompany.co.tz",
)
```

In most cases you should use `environment` instead of `base_url`.

## timeout

Maximum time in seconds to wait for a response from the API. If a request takes longer, it raises a `ConnectionError`.

```python
# Increase timeout for slow networks
client = Malipopay(os.environ["MALIPOPAY_API_KEY"], timeout=60.0)
```

The default of 30 seconds works well for most connections. Increase it if you are on a slow or unreliable network.

## retries

Number of automatic retries when a request fails with a `429` (rate limit) or `5xx` (server error) status. The SDK uses exponential backoff between retries (1s, 2s, 4s, etc., capped at 10s).

```python
# Disable automatic retries
client = Malipopay(os.environ["MALIPOPAY_API_KEY"], retries=0)

# More retries for critical payment flows
client = Malipopay(os.environ["MALIPOPAY_API_KEY"], retries=4)
```

Retries only apply to `429` and `5xx` errors. Client errors (`401`, `403`, `404`, `422`) are never retried because the same request would produce the same error.

## webhook_secret

The secret used to verify incoming webhook signatures. Without this, `client.webhooks.verify()` and `client.webhooks.construct_event()` will raise an error unless you pass the secret directly to those methods.

```python
client = Malipopay(
    os.environ["MALIPOPAY_API_KEY"],
    webhook_secret=os.environ["MALIPOPAY_WEBHOOK_SECRET"],
)

# Now you can verify webhooks without passing the secret each time
event = client.webhooks.construct_event(payload, signature)
```

Get your webhook secret from [app.malipopay.co.tz](https://app.malipopay.co.tz) under **Settings > Webhooks**.

## Sync vs Async

The SDK provides two client classes with identical configuration options:

### Synchronous Client

```python
from malipopay import Malipopay

client = Malipopay(os.environ["MALIPOPAY_API_KEY"], environment="uat")
payment = client.payments.collect({...})
client.close()
```

### Asynchronous Client

```python
from malipopay import AsyncMalipopay

client = AsyncMalipopay(os.environ["MALIPOPAY_API_KEY"], environment="uat")
payment = await client.payments.collect({...})
await client.close()
```

Choose based on your framework:

| Framework  | Client           |
| ---------- | ---------------- |
| Flask      | `Malipopay`      |
| Django     | `Malipopay`      |
| FastAPI    | `AsyncMalipopay` |
| aiohttp    | `AsyncMalipopay` |
| Scripts    | `Malipopay`      |

## Context Managers

Both clients support context managers, which automatically close the underlying HTTP client when you are done:

### Sync

```python
with Malipopay(os.environ["MALIPOPAY_API_KEY"]) as client:
    payment = client.payments.collect({
        "description": "Order #1234",
        "amount": 15000,
        "phoneNumber": "255712345678",
    })
# HTTP client is closed automatically
```

### Async

```python
async with AsyncMalipopay(os.environ["MALIPOPAY_API_KEY"]) as client:
    payment = await client.payments.collect({
        "description": "Order #1234",
        "amount": 15000,
        "phoneNumber": "255712345678",
    })
# HTTP client is closed automatically
```

Context managers are especially useful in scripts and tests where the client has a short lifetime. For long-running applications (web servers), you typically create one client at startup and close it on shutdown.

## Using UAT for Development

UAT (User Acceptance Testing) mirrors the production API but does not move real money. Use it for:

- Building and testing your integration
- Running automated tests in CI/CD
- Training staff on payment flows
- Demonstrating to stakeholders

```bash
# .env.development
MALIPOPAY_API_KEY=mpk_uat_xxxxxxxxxxxxxxxxxxxx
MALIPOPAY_WEBHOOK_SECRET=whsec_uat_xxxxxxxxxxxxxxxxxxxx
```

```python
client = Malipopay(
    os.environ["MALIPOPAY_API_KEY"],
    environment="uat",
    webhook_secret=os.environ.get("MALIPOPAY_WEBHOOK_SECRET"),
)
```

## Full Configuration Example

A production-ready setup with all options:

```python
import os
from malipopay import Malipopay

client = Malipopay(
    os.environ["MALIPOPAY_API_KEY"],
    environment="production" if os.environ.get("APP_ENV") == "production" else "uat",
    timeout=45.0,
    retries=3,
    webhook_secret=os.environ.get("MALIPOPAY_WEBHOOK_SECRET"),
)
```

## Type Hints

The SDK ships with a `py.typed` marker and full type annotations. Your editor will provide autocompletion for all constructor parameters, resource methods, and error classes.

For type checking with mypy, no extra configuration is needed -- the types are included in the package.

## Next Steps

- [Getting Started](./getting-started.md) -- install the SDK and make your first payment
- [Payments](./payments.md) -- collect and disburse payments
- [Webhooks](./webhooks.md) -- receive real-time payment notifications
- [Error Handling](./error-handling.md) -- handle API errors
