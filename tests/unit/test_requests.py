"""Where a call goes, which filters it sends, and how long it waits."""

import asyncio
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

import httpx
import pytest

from malipopay import AsyncMalipopay, Malipopay

# What the server answers on: /api/v<number>/<one of these>. Anything else is a
# 404. Taken from its own list on 1 January 2027, less what no SDK calls.
MOUNTED = "payment|customer|invoice|product|transactions|account|standard|sms"

PATHS = [
    (file.name, path)
    for file in sorted((Path(__file__).parents[2] / "malipopay" / "resources").glob("*.py"))
    for path in re.findall(r'f?"(/[^"{]*)', file.read_text())
]


def test_finds_the_calls() -> None:
    assert len(PATHS) > 100  # sync and async


@pytest.mark.parametrize("file, path", PATHS)
def test_the_server_answers_on_every_path(file: str, path: str) -> None:
    assert re.match(rf"^/api/v\d+/({MOUNTED})(/|$)", path), file


def sent(kind: str, call: Callable[[Any], Any], **options: Any) -> httpx.Request:
    """The request one call makes, on the sync or the async client."""
    seen: List[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"success": True, "data": {}})

    if kind == "sync":
        client = Malipopay("test-key", **options)
        client._http._client._transport = httpx.MockTransport(answer)
        call(client)
    else:

        async def run() -> None:
            async_client = AsyncMalipopay("test-key", **options)
            async_client._http._client._transport = httpx.MockTransport(answer)
            await call(async_client)

        asyncio.run(run())
    assert len(seen) == 1
    return seen[0]


def query(request: httpx.Request) -> Dict[str, str]:
    return dict(request.url.params)


Call = Callable[[Any, Dict[str, Any]], Any]
DATED: List[Tuple[str, Call]] = [
    ("payments.list", lambda c, p: c.payments.list(p)),
    ("payments.search", lambda c, p: c.payments.search(p)),
    ("customers.list", lambda c, p: c.customers.list(p)),
    ("customers.search", lambda c, p: c.customers.search(p)),
    ("transactions.paginate", lambda c, p: c.transactions.paginate(p)),
]
PAGED: List[Tuple[str, Call]] = DATED[:-1] + [
    ("invoices.list", lambda c, p: c.invoices.list(p)),
    ("products.list", lambda c, p: c.products.list(p)),
    ("transactions.search", lambda c, p: c.transactions.search(p)),
    ("sms.list", lambda c, p: c.sms.list(p)),
    ("sms.search", lambda c, p: c.sms.search(p)),
]
both = pytest.mark.parametrize("kind", ["sync", "async"])


@both
@pytest.mark.parametrize("name, call", DATED)
class TestDates:
    wanted = {"dateFrom": "2027-01-01", "dateTo": "2027-01-31", "status": "PAID"}

    @pytest.mark.parametrize(
        "first, last", [("dateFrom", "dateTo"), ("from", "to"), ("from_date", "to_date")]
    )
    def test_every_name_reaches_the_server(
        self, kind: str, name: str, call: Call, first: str, last: str
    ) -> None:
        mine = {first: "2027-01-01", last: "2027-01-31", "status": "PAID"}
        before = dict(mine)
        assert query(sent(kind, lambda c: call(c, mine))) == self.wanted
        assert mine == before

    def test_the_new_name_wins(self, kind: str, name: str, call: Call) -> None:
        mine = {"from": "2026-01-01", "dateFrom": "2027-01-01"}
        assert query(sent(kind, lambda c: call(c, mine))) == {"dateFrom": "2027-01-01"}


@both
def test_from_and_to_of_an_sms_list_are_phone_numbers(kind: str) -> None:
    mine = {"from": "MYSHOP", "to": "255700000000"}
    assert query(sent(kind, lambda c: c.sms.list(mine))) == mine


@both
@pytest.mark.parametrize("first, last", [("from", "to"), ("from_date", "to_date")])
def test_a_report_takes_from_and_to(kind: str, first: str, last: str) -> None:
    request = sent(kind, lambda c: c.payments.report({first: "2027-01-01", last: "2027-01-31"}))
    assert httpx.Response(200, content=request.content).json() == {
        "from": "2027-01-01",
        "to": "2027-01-31",
    }


@both
@pytest.mark.parametrize("name, call", PAGED)
def test_page_2_is_page_2(kind: str, name: str, call: Call) -> None:
    def skip(params: Dict[str, Any]) -> Any:
        return query(sent(kind, lambda c: call(c, params))).get("skip")

    assert skip({"page": 3, "limit": 25}) == "50"
    assert skip({"page": 2}) == "10"
    assert skip({"page": 1, "limit": 25}) is None
    assert skip({"page": 3, "skip": 7}) == "7"


@both
def test_transactions_paginate_reads_the_page_itself(kind: str) -> None:
    request = sent(kind, lambda c: c.transactions.paginate({"page": 3, "limit": 25}))
    assert query(request) == {"page": "3", "limit": "25"}


@both
def test_tariffs_sends_what_the_server_asks_for(kind: str) -> None:
    mine = {"amount": "1000", "provider": "Vodacom", "category": "C2B", "network": "on"}
    assert query(sent(kind, lambda c: c.transactions.tariffs(mine))) == mine


PARAMS = {"description": "Order 1", "amount": 1000, "phoneNumber": "255700000000"}


@both
class TestWaiting:
    def test_a_read_waits_30_seconds(self, kind: str) -> None:
        request = sent(kind, lambda c: c.payments.verify("ML00001"))
        assert request.extensions["timeout"]["read"] == 30

    @pytest.mark.parametrize(
        "call",
        [
            lambda c: c.payments.collect(PARAMS),
            lambda c: c.payments.retry("ML00001"),
            lambda c: c.payments.create_link_v2(PARAMS),
            lambda c: c.sms.send(PARAMS),
        ],
    )
    def test_what_is_sent_once_waits_past_the_servers_60(self, kind: str, call: Any) -> None:
        assert sent(kind, call).extensions["timeout"]["read"] == 65

    def test_your_own_timeout_applies_to_both(self, kind: str) -> None:
        for call in (lambda c: c.payments.verify("X"), lambda c: c.payments.collect(PARAMS)):
            assert sent(kind, call, timeout=9).extensions["timeout"]["read"] == 9
