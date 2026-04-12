"""Tests for MaliPoPay client creation and configuration."""

import pytest

from malipopay import AsyncMaliPoPay, MaliPoPay
from malipopay.http_client import BASE_URLS


class TestMaliPoPay:
    def test_requires_api_key(self) -> None:
        with pytest.raises(ValueError, match="API key is required"):
            MaliPoPay("")

    def test_creates_with_api_key(self) -> None:
        client = MaliPoPay("test-key")
        assert client.payments is not None
        assert client.customers is not None
        assert client.invoices is not None
        assert client.products is not None
        assert client.transactions is not None
        assert client.account is not None
        assert client.sms is not None
        assert client.references is not None
        assert client.webhooks is not None
        client.close()

    def test_default_environment_is_production(self) -> None:
        client = MaliPoPay("test-key")
        assert client._http._base_url == BASE_URLS["production"]
        client.close()

    def test_uat_environment(self) -> None:
        client = MaliPoPay("test-key", environment="uat")
        assert client._http._base_url == BASE_URLS["uat"]
        client.close()

    def test_custom_base_url(self) -> None:
        client = MaliPoPay("test-key", base_url="https://custom.example.com")
        assert client._http._base_url == "https://custom.example.com"
        client.close()

    def test_custom_timeout(self) -> None:
        client = MaliPoPay("test-key", timeout=60.0)
        assert client._http._timeout == 60.0
        client.close()

    def test_custom_retries(self) -> None:
        client = MaliPoPay("test-key", retries=5)
        assert client._http._retries == 5
        client.close()

    def test_context_manager(self) -> None:
        with MaliPoPay("test-key") as client:
            assert client.payments is not None


class TestAsyncMaliPoPay:
    def test_requires_api_key(self) -> None:
        with pytest.raises(ValueError, match="API key is required"):
            AsyncMaliPoPay("")

    def test_creates_with_api_key(self) -> None:
        client = AsyncMaliPoPay("test-key")
        assert client.payments is not None
        assert client.customers is not None
        assert client.invoices is not None
        assert client.products is not None
        assert client.transactions is not None
        assert client.account is not None
        assert client.sms is not None
        assert client.references is not None
        assert client.webhooks is not None

    def test_uat_environment(self) -> None:
        client = AsyncMaliPoPay("test-key", environment="uat")
        assert client._http._base_url == BASE_URLS["uat"]

    def test_webhook_secret(self) -> None:
        client = AsyncMaliPoPay("test-key", webhook_secret="whsec_test")
        assert client.webhooks._secret == "whsec_test"
