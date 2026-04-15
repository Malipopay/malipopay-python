"""Tests for Malipopay error classes."""

from malipopay.errors import (
    ApiError,
    AuthenticationError,
    ConnectionError,
    MalipopayError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    ValidationError,
)


class TestMalipopayError:
    def test_base_error(self) -> None:
        err = MalipopayError("something went wrong", status_code=500, code=1001)
        assert str(err) == "something went wrong"
        assert err.message == "something went wrong"
        assert err.status_code == 500
        assert err.code == 1001
        assert err.details is None

    def test_base_error_with_details(self) -> None:
        err = MalipopayError("fail", details="extra info")
        assert err.details == "extra info"

    def test_is_exception(self) -> None:
        assert issubclass(MalipopayError, Exception)


class TestAuthenticationError:
    def test_defaults(self) -> None:
        err = AuthenticationError()
        assert err.status_code == 401
        assert "Invalid API key" in err.message

    def test_custom_message(self) -> None:
        err = AuthenticationError("Token expired")
        assert err.message == "Token expired"
        assert err.status_code == 401

    def test_is_malipopay_error(self) -> None:
        assert issubclass(AuthenticationError, MalipopayError)


class TestPermissionError:
    def test_defaults(self) -> None:
        err = PermissionError()
        assert err.status_code == 403
        assert "Insufficient permissions" in err.message

    def test_is_malipopay_error(self) -> None:
        assert issubclass(PermissionError, MalipopayError)


class TestNotFoundError:
    def test_defaults(self) -> None:
        err = NotFoundError()
        assert err.status_code == 404
        assert "not found" in err.message

    def test_is_malipopay_error(self) -> None:
        assert issubclass(NotFoundError, MalipopayError)


class TestValidationError:
    def test_defaults(self) -> None:
        err = ValidationError("Invalid phone number")
        assert err.status_code == 422
        assert err.fields is None

    def test_with_fields(self) -> None:
        fields = {"phoneNumber": "Must start with 255"}
        err = ValidationError("Validation failed", fields=fields)
        assert err.fields == fields
        assert err.status_code == 422

    def test_is_malipopay_error(self) -> None:
        assert issubclass(ValidationError, MalipopayError)


class TestRateLimitError:
    def test_defaults(self) -> None:
        err = RateLimitError()
        assert err.status_code == 429
        assert "Rate limit" in err.message
        assert err.retry_after is None

    def test_with_retry_after(self) -> None:
        err = RateLimitError(retry_after=30)
        assert err.retry_after == 30

    def test_is_malipopay_error(self) -> None:
        assert issubclass(RateLimitError, MalipopayError)


class TestApiError:
    def test_custom_status(self) -> None:
        err = ApiError("Internal Server Error", status_code=500)
        assert err.status_code == 500
        assert err.code is None

    def test_with_code(self) -> None:
        err = ApiError("Bad Gateway", status_code=502, code=2001)
        assert err.code == 2001

    def test_is_malipopay_error(self) -> None:
        assert issubclass(ApiError, MalipopayError)


class TestConnectionError:
    def test_defaults(self) -> None:
        err = ConnectionError()
        assert err.message == "Connection failed"
        assert err.status_code is None

    def test_custom_message(self) -> None:
        err = ConnectionError("DNS resolution failed")
        assert err.message == "DNS resolution failed"

    def test_is_malipopay_error(self) -> None:
        assert issubclass(ConnectionError, MalipopayError)
