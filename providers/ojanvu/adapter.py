"""Synchronous and asynchronous OJANVU provider adapters."""

from __future__ import annotations

from typing import Any

import httpx
from quantum_core import (
    AsyncProviderAdapter,
    BackendInfo,
    ExecutionResult,
    HardwareCapabilities,
    JobRecord,
    JobSubmission,
    ProviderAdapter,
)
from quantumconnect import ConnectionConfig, Credentials, map_http_error, map_request_exception

from .authentication import build_auth_headers, resolve_base_url
from .backends import parse_backend
from .capabilities import parse_capabilities
from .execution import build_submission_payload, parse_job_record
from .results import parse_execution_result


class OjanvuAdapter(ProviderAdapter):
    """Synchronous adapter for OJANVU quantum hardware."""

    provider_name = "ojanvu"
    supports_cancel = True

    def __init__(
        self,
        *,
        credentials: Credentials,
        connection_config: ConnectionConfig | None = None,
        base_url: str | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self._credentials = credentials
        self._config = connection_config or ConnectionConfig()
        self._base_url = resolve_base_url(base_url)
        self._secret = credentials.api_key or credentials.token
        self._client = http_client or httpx.Client(
            base_url=self._base_url,
            headers=build_auth_headers(credentials),
            timeout=self._config.to_httpx_timeout(),
            limits=self._config.to_httpx_limits(),
        )

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        try:
            resp = self._client.request(method, path, **kwargs)
        except httpx.RequestError as exc:
            raise map_request_exception(exc, provider=self.provider_name) from exc
        if resp.status_code >= 400:
            raise map_http_error(
                resp,
                provider=self.provider_name,
                secret_to_mask=self._secret,
            )
        return dict(resp.json())

    def authenticate(self) -> None:
        self._request("GET", "/auth/verify")

    def list_backends(self) -> list[BackendInfo]:
        data = self._request("GET", "/backends")
        items = data.get("backends", [])
        return [parse_backend(item) for item in items]

    def get_backend(self, backend_id: str) -> BackendInfo:
        data = self._request("GET", f"/backends/{backend_id}")
        return parse_backend(data)

    def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        data = self._request("GET", f"/backends/{backend_id}/capabilities")
        return parse_capabilities(data)

    def submit_job(self, submission: JobSubmission) -> JobRecord:
        # Non-idempotent POST: never auto-retry on failure.
        payload = build_submission_payload(submission)
        data = self._request("POST", "/jobs", json=payload)
        return parse_job_record(data)

    def get_job(self, job_id: str) -> JobRecord:
        data = self._request("GET", f"/jobs/{job_id}")
        return parse_job_record(data)

    def get_job_result(self, job_id: str) -> ExecutionResult:
        data = self._request("GET", f"/jobs/{job_id}/result")
        return parse_execution_result(job_id, data)

    def cancel_job(self, job_id: str) -> JobRecord:
        data = self._request("POST", f"/jobs/{job_id}/cancel")
        return parse_job_record(data)


class AsyncOjanvuAdapter(AsyncProviderAdapter):
    """Asynchronous adapter for OJANVU quantum hardware."""

    provider_name = "ojanvu"
    supports_cancel = True

    def __init__(
        self,
        *,
        credentials: Credentials,
        connection_config: ConnectionConfig | None = None,
        base_url: str | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self._credentials = credentials
        self._config = connection_config or ConnectionConfig()
        self._base_url = resolve_base_url(base_url)
        self._secret = credentials.api_key or credentials.token
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(
            base_url=self._base_url,
            headers=build_auth_headers(credentials),
            timeout=self._config.to_httpx_timeout(),
            limits=self._config.to_httpx_limits(),
        )

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        try:
            resp = await self._client.request(method, path, **kwargs)
        except httpx.RequestError as exc:
            raise map_request_exception(exc, provider=self.provider_name) from exc
        if resp.status_code >= 400:
            raise map_http_error(
                resp,
                provider=self.provider_name,
                secret_to_mask=self._secret,
            )
        return dict(resp.json())

    async def authenticate(self) -> None:
        await self._request("GET", "/auth/verify")

    async def list_backends(self) -> list[BackendInfo]:
        data = await self._request("GET", "/backends")
        return [parse_backend(item) for item in data.get("backends", [])]

    async def get_backend(self, backend_id: str) -> BackendInfo:
        data = await self._request("GET", f"/backends/{backend_id}")
        return parse_backend(data)

    async def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        data = await self._request("GET", f"/backends/{backend_id}/capabilities")
        return parse_capabilities(data)

    async def submit_job(self, submission: JobSubmission) -> JobRecord:
        payload = build_submission_payload(submission)
        data = await self._request("POST", "/jobs", json=payload)
        return parse_job_record(data)

    async def get_job(self, job_id: str) -> JobRecord:
        data = await self._request("GET", f"/jobs/{job_id}")
        return parse_job_record(data)

    async def get_job_result(self, job_id: str) -> ExecutionResult:
        data = await self._request("GET", f"/jobs/{job_id}/result")
        return parse_execution_result(job_id, data)

    async def cancel_job(self, job_id: str) -> JobRecord:
        data = await self._request("POST", f"/jobs/{job_id}/cancel")
        return parse_job_record(data)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()
