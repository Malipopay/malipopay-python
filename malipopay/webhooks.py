"""Webhook signature verification for Malipopay."""

from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any, Dict, Optional, Union

from .errors import MalipopayError


class Webhooks:
    """Verify and parse incoming Malipopay webhook events."""

    def __init__(self, secret: Optional[str] = None) -> None:
        self._secret = secret

    def verify(
        self,
        payload: Union[str, bytes],
        signature: str,
        secret: Optional[str] = None,
    ) -> bool:
        """Verify a webhook signature using HMAC-SHA256.

        Args:
            payload: The raw request body as string or bytes.
            signature: The signature from the ``x-malipopay-signature`` header.
            secret: Optional override for the webhook secret.

        Returns:
            ``True`` if the signature is valid, ``False`` otherwise.

        Raises:
            MalipopayError: If no webhook secret is available.
        """
        key = secret or self._secret
        if not key:
            raise MalipopayError(
                "Webhook secret is required. Pass it to the Malipopay constructor or to this method."
            )

        if isinstance(payload, bytes):
            payload_bytes = payload
        else:
            payload_bytes = payload.encode("utf-8")

        expected = hmac.new(
            key.encode("utf-8"),
            payload_bytes,
            hashlib.sha256,
        ).hexdigest()

        sig = signature[7:] if signature.startswith("sha256=") else signature

        try:
            return hmac.compare_digest(expected, sig)
        except Exception:
            return False

    def construct_event(
        self,
        payload: Union[str, bytes],
        signature: str,
        secret: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Verify signature and parse the webhook payload.

        Args:
            payload: The raw request body.
            signature: The signature header value.
            secret: Optional override for the webhook secret.

        Returns:
            The message as a dictionary, with every field at the top level:
            ``event`` (what happened, such as ``payment.confirmed``),
            ``reference``, ``amount``, ``status`` and more. See
            :class:`malipopay.types.WebhookEvent`.

        Raises:
            MalipopayError: If verification fails or the payload is not valid JSON.
        """
        if not self.verify(payload, signature, secret):
            raise MalipopayError("Webhook signature verification failed")

        body = payload if isinstance(payload, str) else payload.decode("utf-8")

        try:
            return json.loads(body)  # type: ignore[no-any-return]
        except (json.JSONDecodeError, ValueError):
            raise MalipopayError("Invalid webhook payload: not valid JSON")

    @staticmethod
    def sign(payload: str, secret: str) -> str:
        """Create a webhook signature for a payload.

        Args:
            payload: The JSON string to sign.
            secret: The webhook secret.

        Returns:
            The signature prefixed with ``sha256=``.
        """
        digest = hmac.new(
            secret.encode("utf-8"),
            payload.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return f"sha256={digest}"
