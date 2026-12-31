"""Connection configuration and HTTP error mapping helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx
from quantum_core import (
    AuthenticationError,
    BackendNotFoundError,
    ProviderError,
    ProviderTimeoutError,
    RateLimitError,
)


@dataclass(frozen=True)
class ConnectionConfig:
    """HTTP connection, timeout, and idempotent-read retry settings."""

    connect_timeout: float = 10.0
    request_timeout: float = 30.0
    max_retries: int = 2
    backoff_factor: float = 0.5
    max_connections: int = 20
    max_keepalive_connections: int = 10

    def to_httpx_timeout(self) -> httpx.Timeout:
        return httpx.Timeout(timeout=self.request_timeout, connect=self.connect_timeout)

    def to_httpx_limits(self) -> httpx.Limits:
        return httpx.Limits(
            max_connections=self.max_connections,
            max_keepalive_connections=self.max_keepalive_connections,
        )


def map_http_error(
    response: httpx.Response,
    *,
    provider: str,
    secret_to_mask: str | None = None,
) -> ProviderError | AuthenticationError | BackendNotFoundError | RateLimitError:
    """Map an HTTP error response into a structured Quorix exception."""
    status = response.status_code
    detail = response.text[:300] if response.text else response.reason_phrase

    if status in (401, 403):
        raise AuthenticationError(
            f"[{provider}] Authentication failed (HTTP {status}): {detail}",
            secret_to_mask=secret_to_mask,
        )
    if status == 404:
        raise BackendNotFoundError(
            f"[{provider}] Resource not found (HTTP 404): {detail}",
            secret_to_mask=secret_to_mask,
        )
    if status == 429:
        raise RateLimitError(
            f"[{provider}] Rate limit exceeded (HTTP 429): {detail}",
            secret_to_mask=secret_to_mask,
        )
    raise ProviderError(
        f"[{provider}] Provider API error (HTTP {status}): {detail}",
        secret_to_mask=secret_to_mask,
    )


def map_request_exception(exc: httpx.RequestError, *, provider: str) -> Exception:
    """Map an HTTPX transport/timeout error into a structured Quorix exception."""
    if isinstance(exc, httpx.TimeoutException):
        return ProviderTimeoutError(f"[{provider}] Request timed out: {exc}")
    return ProviderError(f"[{provider}] Network error: {exc}")


def sync_http_request(
    client: httpx.Client,
    method: str,
    path: str,
    *,
    provider: str,
    secret_to_mask: str | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    """Execute a synchronous HTTP request and map errors uniformly."""
    try:
        resp = client.request(method, path, **kwargs)
    except httpx.RequestError as exc:
        raise map_request_exception(exc, provider=provider) from exc
    if resp.status_code >= 400:
        raise map_http_error(resp, provider=provider, secret_to_mask=secret_to_mask)
    if not resp.content:
        return {}
    return dict(resp.json())


async def async_http_request(
    client: httpx.AsyncClient,
    method: str,
    path: str,
    *,
    provider: str,
    secret_to_mask: str | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    """Execute an asynchronous HTTP request and map errors uniformly."""
    try:
        resp = await client.request(method, path, **kwargs)
    except httpx.RequestError as exc:
        raise map_request_exception(exc, provider=provider) from exc
    if resp.status_code >= 400:
        raise map_http_error(resp, provider=provider, secret_to_mask=secret_to_mask)
    if not resp.content:
        return {}
    return dict(resp.json())
