"""The messages Malipopay really sends, and the guides' own code run on them."""

import asyncio
import contextlib
import io
import json
import re
import sys
import types
from pathlib import Path
from typing import Any, List

import pytest

from malipopay import MalipopayError, Webhooks

ROOT = Path(__file__).parents[2]
SECRET = "whsec_your_secret"  # the made-up one in the guides
# One body per line, exactly as the server builds it, with made-up values.
BODIES = (Path(__file__).parents[1] / "fixtures" / "webhooks.jsonl").read_text().splitlines()
each = pytest.mark.parametrize("body", BODIES, ids=[json.loads(b)["event"] for b in BODIES])


def test_covers_the_six_payment_and_payout_events() -> None:
    assert [json.loads(b)["event"] for b in BODIES] == [
        "payment.confirmed",
        "payment.failed",
        "payment.refunded",
        "payout.approved",
        "payout.confirmed",
        "payout.failed",
    ]


@each
def test_arrives_whole_with_no_data_field(body: str) -> None:
    event = Webhooks(SECRET).construct_event(body.encode(), Webhooks.sign(body, SECRET))
    assert event == json.loads(body)
    assert "data" not in event


@each
def test_refused_when_the_body_was_changed(body: str) -> None:
    changed = re.sub(r'"amount":\d+', '"amount":9999999', body, count=1)
    assert changed != body
    with pytest.raises(MalipopayError, match="verification failed"):
        Webhooks(SECRET).construct_event(changed, Webhooks.sign(body, SECRET))


@each
def test_refused_with_a_wrong_secret(body: str) -> None:
    with pytest.raises(MalipopayError, match="verification failed"):
        Webhooks(SECRET).construct_event(body, Webhooks.sign(body, "whsec_other"))


def test_an_event_this_version_does_not_know_reaches_your_code() -> None:
    body = BODIES[0].replace("payment.confirmed", "payment.invented_later")
    event = Webhooks(SECRET).construct_event(body, Webhooks.sign(body, SECRET))
    assert event["event"] == "payment.invented_later"


def test_the_types_name_the_fields_that_arrive() -> None:
    from malipopay.types import WebhookEvent

    for body in BODIES:
        assert set(json.loads(body)) <= set(WebhookEvent.__annotations__)
    assert "data" not in WebhookEvent.__annotations__


# -- the guides' webhook examples, run as they are ------------------------------


class Request:
    """As much of a Flask, Django or FastAPI request as the examples use."""

    def __init__(self, body: str, signature: str) -> None:
        self._body = body.encode()
        self.method = "POST"
        self.headers = {"x-malipopay-signature": signature, "X-Malipopay-Signature": signature}

    def get_data(self, as_text: bool = False) -> Any:
        return self._body.decode() if as_text else self._body


class DjangoRequest(Request):
    @property
    def body(self) -> bytes:
        return self._body


class FastApiRequest(Request):
    async def body(self) -> bytes:
        return self._body


class HttpError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        self.status = status_code


class App:
    def __init__(self, *_args: Any) -> None:
        self.handler: Any = None

    def route(self, *_args: Any, **_kwargs: Any) -> Any:
        return lambda handler: setattr(self, "handler", handler) or handler

    post = route


def keep(value: Any, *_args: Any) -> Any:
    return value


def json_response(body: Any, status: int = 200) -> Any:
    return body, status


def examples() -> List[Any]:
    found = []
    for name in ("README.md", "docs/webhooks.md"):
        for code in re.findall(r"```python\n(.*?)```", (ROOT / name).read_text(), re.S):
            if "construct_event(" in code:
                found.append(pytest.param(code, id=f"{name}-{len(found)}"))
    found.append(
        pytest.param((ROOT / "examples/webhook_handler.py").read_text(), id="examples/webhook_handler.py")
    )
    return found


def test_finds_the_examples() -> None:
    assert len(examples()) == 6


def order_total(reference: Any) -> Any:
    """The merchant's own records."""
    return {"ORDER-1001": 45000}.get(reference)


def the_guides_check() -> str:
    """The check the guide prints once and its examples use."""
    blocks = re.findall(r"```python\n(.*?)```", (ROOT / "docs/webhooks.md").read_text(), re.S)
    return next((code for code in blocks if code.startswith("def paid_in_full(")), "")


def runner(code: str, monkeypatch: pytest.MonkeyPatch) -> Any:
    def module(name: str, **names: Any) -> None:
        monkeypatch.setitem(sys.modules, name, types.ModuleType(name))
        vars(sys.modules[name]).update(names)

    flask_request = types.SimpleNamespace()
    module("flask", Flask=App, jsonify=keep, request=flask_request)
    module("fastapi", FastAPI=App, Request=Request, HTTPException=HttpError)
    for name in ("django", "django.views", "django.views.decorators"):
        module(name)
    module("django.http", JsonResponse=json_response)
    module("django.views.decorators.csrf", csrf_exempt=keep)
    module("django.views.decorators.http", require_POST=keep)
    monkeypatch.setenv("MALIPOPAY_API_KEY", "k")
    monkeypatch.setenv("MALIPOPAY_WEBHOOK_SECRET", SECRET)

    def run(body: str, signature: str) -> Any:
        """The status the example answers with, and what it printed."""
        request = Request(body, signature)
        for name in ("get_data", "headers"):
            setattr(flask_request, name, getattr(request, name))
        scope: Any = {"__name__": "guide", "raw_body": body, "request": request, "order_total": order_total}
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            try:
                exec(the_guides_check(), scope)
                exec(code, scope)
                if "fastapi" in code:
                    answer = asyncio.run(scope["app"].handler(FastApiRequest(body, signature)))
                elif "django" in code:
                    answer = scope["malipopay_webhook"](DjangoRequest(body, signature))
                elif "app" in scope:
                    answer = scope["app"].handler()
                else:
                    answer = None  # the README's first example has no handler
            except HttpError as error:
                answer = ({}, error.status)
            except MalipopayError:
                answer = ({}, 400)
        return (answer[1] if isinstance(answer, tuple) else 200), said.getvalue()

    return run


@pytest.mark.parametrize("code", examples())
def test_the_guides_example_runs_on_a_real_message(code: str, monkeypatch: pytest.MonkeyPatch) -> None:
    run = runner(code, monkeypatch)
    for body in BODIES:
        signature = Webhooks.sign(body, SECRET)
        assert run(body, signature)[0] == 200
        assert run(body.replace('"amount":', '"amount":1'), signature)[0] == 400
    assert "ML00001" in run(BODIES[0], Webhooks.sign(BODIES[0], SECRET))[1]


acting = pytest.mark.parametrize("code", [e for e in examples() if "payment.confirmed" in e.values[0]])


def test_finds_the_examples_that_act_on_a_payment() -> None:
    assert sum("payment.confirmed" in example.values[0] for example in examples()) == 5
    assert the_guides_check()


@acting
@pytest.mark.parametrize("fields", [{}, {"status": "PAID"}, {"amount": 50000}], ids=str)
def test_a_whole_payment_counts_as_paid(code: str, fields: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    body = json.dumps({**json.loads(BODIES[0]), **fields})
    status, said = runner(code, monkeypatch)(body, Webhooks.sign(body, SECRET))
    assert status == 200
    assert "Paid in full: ML00001" in said
    assert "Not paid in full" not in said


@acting
@pytest.mark.parametrize(
    "fields",
    [
        {"status": "PARTIAL", "amount": 20000},
        {"status": "PARTIAL"},
        {"amount": 44999},
        {"customerReference": None},
        {"customerReference": "ORDER-9999"},
    ],
    ids=str,
)
def test_anything_less_does_not(code: str, fields: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    body = json.dumps({**json.loads(BODIES[0]), **fields})
    status, said = runner(code, monkeypatch)(body, Webhooks.sign(body, SECRET))
    assert status == 200
    assert "Not paid in full: ML00001" in said
    assert "Paid in full" not in said
