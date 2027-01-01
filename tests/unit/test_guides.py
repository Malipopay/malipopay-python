"""The guides show only calls an API key may make, with fields the server reads.

The other calls say in their own docstring that a key cannot use them.
"""

import importlib
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
CLOSED = {
    "payments": ["disburse", "approve", "confirm_approval", "dashboard", "report"],
    "customers": ["create", "list", "search"],
    "invoices": ["update", "approve_draft", "next_invoice_no", "dashboard"],
    "products": ["create", "update"],
    "transactions": ["list", "get", "search", "paginate"],
    "account": ["transactions", "search_transactions", "get_transaction"],
}
NOT_READ = re.compile(r"\b(unitPrice|dueDate|taxRate|invoiceId|customerId|customerName|customer_name|callbackUrl|callback_url|redirectUrl|bankCode|MOBILE_MONEY|expiresIn|paymentUrl)\b")
FILES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md")), *sorted((ROOT / "examples").glob("*.py"))]


def code(path):
    text = path.read_text()
    return re.findall(r"```\w+\n(.*?)```", text, re.S) if path.suffix == ".md" else [text]


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.name)
def test_shows_only_what_an_api_key_can_do(path):
    for block in code(path):
        for resource, methods in CLOSED.items():
            assert not re.search(rf"\.{resource}\.({'|'.join(methods)})\(", block)
        assert not NOT_READ.search(block)
        if ".collect(" in block:
            assert not re.search(r"\bprovider\b", block)


@pytest.mark.parametrize("prefix", ["", "Async"])
@pytest.mark.parametrize("resource, method", [(r, m) for r, methods in CLOSED.items() for m in methods])
def test_the_call_says_that_it_needs_a_dashboard_sign_in(prefix, resource, method):
    module = importlib.import_module(f"malipopay.resources.{resource}")
    doc = getattr(getattr(module, prefix + resource.capitalize()), method).__doc__
    assert "not open to API keys yet" in (doc or "")
