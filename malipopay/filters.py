"""The filters of a list, in the names the server reads."""

from __future__ import annotations

from typing import Any, Dict, Optional

Params = Dict[str, Any]


def with_skip(params: Optional[Params]) -> Optional[Params]:
    """Add the row number that starts the page asked for.

    The lists start at ``skip`` and do not look at ``page``, so asking for page 2
    used to return page 1 again. ``transactions.paginate`` does read ``page``.
    """
    page = int((params or {}).get("page") or 1)
    if not params or page < 2 or params.get("skip") is not None:
        return params
    return {**params, "skip": (page - 1) * int(params.get("limit") or 10)}


def with_dates(params: Optional[Params]) -> Optional[Params]:
    """Send the dates as ``dateFrom`` and ``dateTo``.

    Before 1.2.0 this SDK sent them as they came. The server ignored every other
    name, so a list for one month held every month. The old names are accepted.
    """
    if not params:
        return params
    return _rename(params, "dateFrom", "dateTo")


def report_dates(params: Params) -> Params:
    """A payment report reads ``from`` and ``to``, unlike the lists."""
    return _rename(params, "from", "to")


def _rename(params: Params, first: str, last: str) -> Params:
    sent = dict(params)
    for name, others in ((first, ("from", "from_date")), (last, ("to", "to_date"))):
        for other in others:
            if other != name and other in sent:
                value = sent.pop(other)
                sent.setdefault(name, value)
    return sent
