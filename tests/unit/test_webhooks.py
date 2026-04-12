"""Tests for webhook signature verification."""

import json

import pytest

from malipopay import MaliPoPayError, Webhooks


SECRET = "whsec_test_secret_123"


class TestWebhooks:
    def setup_method(self) -> None:
        self.webhooks = Webhooks(SECRET)

    def test_sign_creates_prefixed_signature(self) -> None:
        payload = '{"type":"payment.completed","data":{}}'
        sig = Webhooks.sign(payload, SECRET)
        assert sig.startswith("sha256=")
        assert len(sig) == 7 + 64  # "sha256=" + 64 hex chars

    def test_verify_valid_signature(self) -> None:
        payload = '{"type":"payment.completed","data":{}}'
        sig = Webhooks.sign(payload, SECRET)
        assert self.webhooks.verify(payload, sig) is True

    def test_verify_invalid_signature(self) -> None:
        payload = '{"type":"payment.completed","data":{}}'
        assert self.webhooks.verify(payload, "sha256=invalid") is False

    def test_verify_without_prefix(self) -> None:
        payload = '{"type":"payment.completed","data":{}}'
        sig = Webhooks.sign(payload, SECRET)
        raw_sig = sig[7:]  # strip "sha256="
        assert self.webhooks.verify(payload, raw_sig) is True

    def test_verify_bytes_payload(self) -> None:
        payload = b'{"type":"payment.completed","data":{}}'
        sig = Webhooks.sign(payload.decode("utf-8"), SECRET)
        assert self.webhooks.verify(payload, sig) is True

    def test_verify_requires_secret(self) -> None:
        wh = Webhooks()
        with pytest.raises(MaliPoPayError, match="Webhook secret is required"):
            wh.verify("payload", "sig")

    def test_verify_with_override_secret(self) -> None:
        wh = Webhooks()  # no default secret
        payload = '{"type":"payment.completed","data":{}}'
        sig = Webhooks.sign(payload, SECRET)
        assert wh.verify(payload, sig, secret=SECRET) is True

    def test_construct_event_valid(self) -> None:
        event_data = {
            "type": "payment.completed",
            "data": {"reference": "PAY-123", "amount": 10000},
            "timestamp": "2026-04-12T10:00:00Z",
            "reference": "PAY-123",
        }
        payload = json.dumps(event_data)
        sig = Webhooks.sign(payload, SECRET)

        event = self.webhooks.construct_event(payload, sig)
        assert event["type"] == "payment.completed"
        assert event["data"]["reference"] == "PAY-123"
        assert event["timestamp"] == "2026-04-12T10:00:00Z"

    def test_construct_event_invalid_signature(self) -> None:
        payload = '{"type":"payment.completed","data":{}}'
        with pytest.raises(MaliPoPayError, match="signature verification failed"):
            self.webhooks.construct_event(payload, "sha256=bad")

    def test_construct_event_invalid_json(self) -> None:
        payload = "not valid json"
        sig = Webhooks.sign(payload, SECRET)
        with pytest.raises(MaliPoPayError, match="not valid JSON"):
            self.webhooks.construct_event(payload, sig)
