"""HTTP client for Malipopay API with sync and async support."""

from __future__ import annotations

import asyncio
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode, urlsplit

import httpx

from .errors import (
    ApiError,
    AuthenticationError,
    ConnectionError,
    MalipopayError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    ValidationError,
)

BASE_URLS = {
    "production": "https://core-prod.malipopay.co.tz",
    "uat": "https://core-uat.malipopay.co.tz",
}

DEFAULT_TIMEOUT = 30.0  # seconds, for reads
# The server gives up after 60 seconds and says so with a 504. Waiting a little
# longer gets that answer, instead of both sides giving up at the same moment.
DEFAULT_SEND_TIMEOUT = 65.0
DEFAULT_RETRIES = 2  # for reads; see _retries_for


def _build_url(base_url: str, path: str, params: Optional[Dict[str, Any]] = None) -> str:
    url = base_url.rstrip("/") + "/" + path.lstrip("/")
    if params:
        filtered = {k: str(v) for k, v in params.items() if v is not None}
        if filtered:
            url = url + "?" + urlencode(filtered)
    return url


def _map_error(status_code: int, body: Dict[str, Any], headers: httpx.Headers) -> MalipopayError:
    message = body.get("message", "") or f"HTTP {status_code}"

    if status_code == 401:
        return AuthenticationError(message)
    elif status_code == 403:
        return PermissionError(message)
    elif status_code == 404:
        return NotFoundError(message)
    elif status_code == 422:
        return ValidationError(message)
    elif status_code == 429:
        retry_after_raw = headers.get("retry-after")
        retry_after = int(retry_after_raw) if retry_after_raw else None
        return RateLimitError(message, retry_after=retry_after)
    else:
        return ApiError(message, status_code=status_code, code=body.get("code"))


def _is_retryable(status_code: int) -> bool:
    return status_code == 429 or status_code >= 500


def _is_read(method: str, url: str) -> bool:
    """Whether a request only reads, so that sending it again changes nothing.

    The HTTP method is not enough: GET /payment/retry/<reference> sends the payer
    a new prompt. PUT is no safer than POST here: PUT /payment makes a payment.
    """
    return method == "GET" and "/payment/retry/" not in urlsplit(url).path


def _retries_for(method: str, url: str, asked: Optional[int]) -> int:
    """How often to repeat: reads only, whatever the merchant asked for.

    A 429 follows the same rule. Nothing is created when the rate limit answers,
    but it asks for a 60 second wait, so repeating after 1 and 2 seconds only adds
    refused requests. On payments.retry it means a prompt is already out.
    """
    if not _is_read(method, url):
        return 0
    return DEFAULT_RETRIES if asked is None else asked


def _timeout_for(method: str, url: str, asked: Optional[float]) -> float:
    """How long to wait: what the merchant asked for, for every call."""
    if asked is not None:
        return asked
    return DEFAULT_TIMEOUT if _is_read(method, url) else DEFAULT_SEND_TIMEOUT


def _unanswered(message: str, method: str, url: str) -> ConnectionError:
    """The error for a request that got no answer and may have been carried out."""
    if _is_read(method, url):
        return ConnectionError(message)
    if "/payment" in urlsplit(url).path:
        advice = "The payment may exist: check its status by reference before trying again."
    else:
        advice = "The request may have been carried out: check before trying again."
    return ConnectionError(f"{message.rstrip('.')}. {advice}")


def _extract_data(json_body: Any) -> Any:
    if isinstance(json_body, dict) and "data" in json_body:
        return json_body["data"]
    return json_body


class HttpClient:
    """Synchronous HTTP client using httpx."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        timeout: Optional[float] = None,
        retries: Optional[int] = None,
    ) -> None:
        self._base_url = base_url
        self._api_key = api_key
        self._timeout = timeout
        self._retries = retries
        self._client = httpx.Client()

    def _headers(self) -> Dict[str, str]:
        return {
            "apiToken": self._api_key,
            "Accept": "application/json",
        }

    # -- public verbs --------------------------------------------------------

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        url = _build_url(self._base_url, path, params)
        return self._request("GET", url)

    def post(self, path: str, body: Optional[Any] = None) -> Any:
        url = _build_url(self._base_url, path)
        return self._request("POST", url, json_body=body)

    def put(self, path: str, body: Optional[Any] = None) -> Any:
        url = _build_url(self._base_url, path)
        return self._request("PUT", url, json_body=body)

    def delete(self, path: str) -> Any:
        url = _build_url(self._base_url, path)
        return self._request("DELETE", url)

    # -- internal ------------------------------------------------------------

    def _request(
        self,
        method: str,
        url: str,
        json_body: Optional[Any] = None,
        attempt: int = 0,
    ) -> Any:
        timeout = _timeout_for(method, url, self._timeout)
        try:
            response = self._client.request(
                method,
                url,
                json=json_body,
                headers=self._headers(),
                timeout=timeout,
            )
        except httpx.TimeoutException:
            if attempt < _retries_for(method, url, self._retries):
                delay = min(1.0 * (2 ** attempt), 10.0)
                time.sleep(delay)
                return self._request(method, url, json_body, attempt + 1)
            raise _unanswered(f"Request timed out after {timeout}s", method, url)
        except httpx.HTTPError as exc:
            raise _unanswered(str(exc), method, url)

        if response.status_code >= 400:
            body: Dict[str, Any] = {}
            try:
                body = response.json()
            except Exception:
                pass

            error = _map_error(response.status_code, body, response.headers)

            if attempt < _retries_for(method, url, self._retries) and _is_retryable(response.status_code):
                delay = min(1.0 * (2 ** attempt), 10.0)
                time.sleep(delay)
                return self._request(method, url, json_body, attempt + 1)

            raise error

        json_resp = response.json()
        return _extract_data(json_resp)

    def close(self) -> None:
        self._client.close()


class AsyncHttpClient:
    """Asynchronous HTTP client using httpx."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        timeout: Optional[float] = None,
        retries: Optional[int] = None,
    ) -> None:
        self._base_url = base_url
        self._api_key = api_key
        self._timeout = timeout
        self._retries = retries
        self._client = httpx.AsyncClient()

    def _headers(self) -> Dict[str, str]:
        return {
            "apiToken": self._api_key,
            "Accept": "application/json",
        }

    # -- public verbs --------------------------------------------------------

    async def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        url = _build_url(self._base_url, path, params)
        return await self._request("GET", url)

    async def post(self, path: str, body: Optional[Any] = None) -> Any:
        url = _build_url(self._base_url, path)
        return await self._request("POST", url, json_body=body)

    async def put(self, path: str, body: Optional[Any] = None) -> Any:
        url = _build_url(self._base_url, path)
        return await self._request("PUT", url, json_body=body)

    async def delete(self, path: str) -> Any:
        url = _build_url(self._base_url, path)
        return await self._request("DELETE", url)

    # -- internal ------------------------------------------------------------

    async def _request(
        self,
        method: str,
        url: str,
        json_body: Optional[Any] = None,
        attempt: int = 0,
    ) -> Any:
        timeout = _timeout_for(method, url, self._timeout)
        try:
            response = await self._client.request(
                method,
                url,
                json=json_body,
                headers=self._headers(),
                timeout=timeout,
            )
        except httpx.TimeoutException:
            if attempt < _retries_for(method, url, self._retries):
                delay = min(1.0 * (2 ** attempt), 10.0)
                await asyncio.sleep(delay)
                return await self._request(method, url, json_body, attempt + 1)
            raise _unanswered(f"Request timed out after {timeout}s", method, url)
        except httpx.HTTPError as exc:
            raise _unanswered(str(exc), method, url)

        if response.status_code >= 400:
            body: Dict[str, Any] = {}
            try:
                body = response.json()
            except Exception:
                pass

            error = _map_error(response.status_code, body, response.headers)

            if attempt < _retries_for(method, url, self._retries) and _is_retryable(response.status_code):
                delay = min(1.0 * (2 ** attempt), 10.0)
                await asyncio.sleep(delay)
                return await self._request(method, url, json_body, attempt + 1)

            raise error

        json_resp = response.json()
        return _extract_data(json_resp)

    async def close(self) -> None:
        await self._client.aclose()
