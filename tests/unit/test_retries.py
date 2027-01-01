"""What reaches the server when an answer is an error or never comes.

A real local server counts the requests, because that is what a payer feels:
each extra request can be another payment prompt.
"""

import asyncio
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Iterator, List, Union

import pytest

from malipopay import (
    ApiError,
    AsyncMalipopay,
    ConnectionError,
    Malipopay,
    MalipopayError,
    RateLimitError,
)

Answer = Union[int, str]
PARAMS = {"description": "Order 1", "amount": 1000, "phoneNumber": "255700000000"}


class Stub:
    def __init__(self) -> None:
        self.answer: Answer = 502
        self.seen: List[str] = []
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def handle_any(self) -> None:
                stub.seen.append(f"{self.command} {self.path}")
                if stub.answer == "never":
                    threading.Event().wait(0.5)  # time.sleep is patched below
                    return
                if stub.answer == "hang-up":
                    self.close_connection = True
                    return
                body = b'{"success": false, "message": "stub"}'
                self.send_response(int(stub.answer))
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            do_GET = do_POST = do_PUT = do_DELETE = handle_any

            def log_message(self, *args: Any) -> None:
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, args=(0.01,), daemon=True).start()


@pytest.fixture
def stub(monkeypatch: pytest.MonkeyPatch) -> Iterator[Stub]:
    # Keep the waits between repeats out of the test run.
    async def no_wait(_seconds: float) -> None:
        return None

    monkeypatch.setattr("malipopay.http_client.time.sleep", lambda _s: None)
    monkeypatch.setattr("malipopay.http_client.asyncio.sleep", no_wait)
    running = Stub()
    yield running
    running.server.shutdown()
    running.server.server_close()


def call(stub: Stub, kind: str, action: Callable[[Any], Any], **options: Any) -> MalipopayError:
    """Run one failing call on the sync or the async client and return its error."""
    options = {"base_url": stub.url, "timeout": 0.2, **options}
    with pytest.raises(MalipopayError) as caught:
        if kind == "sync":
            with Malipopay("test-key", **options) as client:
                action(client)
        else:

            async def run() -> None:
                async with AsyncMalipopay("test-key", **options) as client:
                    await action(client)

            asyncio.run(run())
    return caught.value


# Everything that creates, sends or changes something. Two are not POSTs:
# create_link_v2 is a PUT that makes a payment, and retry is a GET that sends
# the payer a new prompt.
SENDS_ONCE = {
    "payments.initiate": lambda c: c.payments.initiate(PARAMS),
    "payments.collect": lambda c: c.payments.collect(PARAMS),
    "payments.disburse": lambda c: c.payments.disburse(PARAMS),
    "payments.pay_now": lambda c: c.payments.pay_now({}),
    "payments.approve": lambda c: c.payments.approve({}),
    "payments.confirm_approval": lambda c: c.payments.confirm_approval({}),
    "payments.create_link": lambda c: c.payments.create_link(PARAMS),
    "payments.create_link_v2": lambda c: c.payments.create_link_v2(PARAMS),
    "payments.retry": lambda c: c.payments.retry("MPP-1"),
    "invoices.record_payment": lambda c: c.invoices.record_payment({}),
    "sms.send": lambda c: c.sms.send({}),
}
BOTH = pytest.mark.parametrize("kind", ["sync", "async"])


@BOTH
@pytest.mark.parametrize("answer", [500, 502, 503, 429, "never", "hang-up"])
@pytest.mark.parametrize("name", list(SENDS_ONCE))
def test_sent_once_by_default(stub: Stub, kind: str, answer: Answer, name: str) -> None:
    stub.answer = answer
    call(stub, kind, SENDS_ONCE[name])
    assert len(stub.seen) == 1


@BOTH
@pytest.mark.parametrize("answer", [502, 429, "never"])
def test_reads_are_still_repeated_twice(stub: Stub, kind: str, answer: Answer) -> None:
    stub.answer = answer
    call(stub, kind, lambda c: c.payments.list())
    assert len(stub.seen) == 3


@BOTH
def test_looking_a_payment_up_is_still_repeated(stub: Stub, kind: str) -> None:
    call(stub, kind, lambda c: c.payments.verify("MPP-1"))
    assert len(stub.seen) == 3


# Our own guides once advised retries=2, 3 and 4 for payments.
@BOTH
@pytest.mark.parametrize("answer", [502, 429, "never", "hang-up"])
@pytest.mark.parametrize("name", list(SENDS_ONCE))
def test_the_retries_setting_does_not_make_it_repeat(
    stub: Stub, kind: str, answer: Answer, name: str
) -> None:
    stub.answer = answer
    call(stub, kind, SENDS_ONCE[name], retries=3)
    assert len(stub.seen) == 1


@BOTH
@pytest.mark.parametrize("retries", [0, 1, 3])
def test_the_retries_setting_applies_to_reads(stub: Stub, kind: str, retries: int) -> None:
    call(stub, kind, lambda c: c.payments.list(), retries=retries)
    assert len(stub.seen) == 1 + retries


@BOTH
@pytest.mark.parametrize("answer", ["never", "hang-up"])
def test_unanswered_payment_says_it_may_exist(stub: Stub, kind: str, answer: Answer) -> None:
    stub.answer = answer
    error = call(stub, kind, lambda c: c.payments.collect(PARAMS))
    assert isinstance(error, ConnectionError)
    assert "The payment may exist" in str(error)
    assert "check its status by reference before trying again" in str(error)


@BOTH
def test_timeout_still_says_how_long_it_waited(stub: Stub, kind: str) -> None:
    stub.answer = "never"
    error = call(stub, kind, lambda c: c.payments.collect(PARAMS))
    assert str(error).startswith("Request timed out after 0.2s")


@BOTH
def test_unanswered_sms_does_not_speak_of_a_payment(stub: Stub, kind: str) -> None:
    stub.answer = "never"
    error = call(stub, kind, lambda c: c.sms.send({}))
    assert "may have been carried out" in str(error)
    assert "payment" not in str(error)


@BOTH
def test_unanswered_read_gets_no_warning(stub: Stub, kind: str) -> None:
    stub.answer = "never"
    error = call(stub, kind, lambda c: c.payments.list(), retries=0)
    assert str(error) == "Request timed out after 0.2s"


@BOTH
def test_answers_that_arrive_keep_their_error_types(stub: Stub, kind: str) -> None:
    assert isinstance(call(stub, kind, lambda c: c.payments.collect(PARAMS)), ApiError)
    stub.answer = 429
    assert isinstance(call(stub, kind, lambda c: c.payments.collect(PARAMS)), RateLimitError)
