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
| `timeout`        | `float` | 30 for reads, 65 for the rest | How long to wait for an answer, in seconds |
| `retries`        | `int`   | `2`            | How often a read is repeated. Payments are always sent once |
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

How long to wait for an answer, in seconds. After that, the SDK raises a `ConnectionError`. Leave it out, and the SDK waits:

- **30 seconds for a read**, such as `list`, `get`, `search` and `verify`.
- **65 seconds for everything that is sent once**: a payment, a payout, a link, an invoice, an SMS. Our server itself gives up after 60 seconds and says so with a `504`. At 65 you still get that answer.

A value you set applies to every call. Do not go under 65 on the client you use for payments:

```python
client = Malipopay(os.environ["MALIPOPAY_API_KEY"], timeout=90.0)  # for reads too
```

**A timeout or a `504` on a payment means "not known".** It does not cancel the payment, and the customer may still get the prompt and pay. Read the payment by its reference, and never send it again: see [Error handling](./error-handling.md#when-a-payment-call-gets-no-clear-answer).

An answer in time only confirms that the prompt was sent, not that the customer paid.

## retries

How often a read is repeated by itself. The default is 2, and `0` repeats nothing. Reads are `list`, `get`, `search` and `verify`.

**This never applies to payments.** A payment, a payout, a link, `payments.retry`, an invoice, an SMS and every other call that creates, sends or changes something is sent once, whatever you set.

A repeat happens after a `429`, a `5xx` or a timeout, and waits 1s, 2s, 4s and so on, up to 10s. Other errors (`401`, `403`, `404`, `422`) are never repeated.

Do not repeat payment calls in your own code either. When an answer is lost, the payment may already exist. Each repeat can make another payment and put another prompt on your customer's phone. Your `reference` does not prevent this. What to do instead is in [Error handling](./error-handling.md#when-a-payment-call-gets-no-clear-answer).

To repeat reads more often:

```python
client = Malipopay(os.environ["MALIPOPAY_API_KEY"], retries=4)
```

Before version 1.2.0 the default of 2 applied to payments too. On an older version, set `retries=0` on the client you use for payments.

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
    timeout=90.0,
    webhook_secret=os.environ.get("MALIPOPAY_WEBHOOK_SECRET"),
)
```

## Type Hints

The SDK ships with a `py.typed` marker and full type annotations. Your editor will provide autocompletion for all constructor parameters, resource methods, and error classes.

For type checking with mypy, no extra configuration is needed -- the types are included in the package.

## Next Steps

- [Getting Started](./getting-started.md) -- install the SDK and make your first payment
- [Payments](./payments.md) -- collect money and share payment links
- [Webhooks](./webhooks.md) -- receive real-time payment notifications
- [Error Handling](./error-handling.md) -- handle API errors
