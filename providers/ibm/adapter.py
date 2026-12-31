"""Synchronous and asynchronous IBM Quantum provider adapters."""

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
from quantumconnect import (
    ConnectionConfig,
    Credentials,
    async_http_request,
    sync_http_request,
)

from .authentication import build_auth_headers, resolve_base_url
from .backends import parse_backend
from .capabilities import parse_capabilities
from .execution import build_submission_payload, parse_job_record
from .results import parse_execution_result


class IbmAdapter(ProviderAdapter):
    """Synchronous adapter for IBM Quantum hardware."""

    provider_name = "ibm"
    supports_cancel = True
    supports_backend_status = True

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
        return sync_http_request(
            self._client,
            method,
            path,
            provider=self.provider_name,
            secret_to_mask=self._secret,
            **kwargs,
        )

    def authenticate(self) -> None:
        self._request("GET", "/backends")

    def list_backends(self) -> list[BackendInfo]:
        data = self._request("GET", "/backends")
        return [parse_backend(item) for item in data.get("devices", data.get("backends", []))]

    def get_backend(self, backend_id: str) -> BackendInfo:
        data = self._request("GET", f"/backends/{backend_id}/configuration")
        return parse_backend(data)

    def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        data = self._request("GET", f"/backends/{backend_id}/configuration")
        return parse_capabilities(data)

    def get_backend_status(self, backend_id: str) -> dict[str, Any]:
        return self._request("GET", f"/backends/{backend_id}/status")

    def submit_job(self, submission: JobSubmission) -> JobRecord:
        payload = build_submission_payload(submission)
        data = self._request("POST", "/jobs", json=payload)
        return parse_job_record(data)

    def get_job(self, job_id: str) -> JobRecord:
        data = self._request("GET", f"/jobs/{job_id}")
        return parse_job_record(data)

    def get_job_result(self, job_id: str) -> ExecutionResult:
        data = self._request("GET", f"/jobs/{job_id}/results")
        return parse_execution_result(job_id, data)

    def cancel_job(self, job_id: str) -> JobRecord:
        data = self._request("POST", f"/jobs/{job_id}/cancel")
        return parse_job_record(data)


class AsyncIbmAdapter(AsyncProviderAdapter):
    """Asynchronous adapter for IBM Quantum hardware."""

    provider_name = "ibm"
    supports_cancel = True
    supports_backend_status = True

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
        return await async_http_request(
            self._client,
            method,
            path,
            provider=self.provider_name,
            secret_to_mask=self._secret,
            **kwargs,
        )

    async def authenticate(self) -> None:
        await self._request("GET", "/backends")

    async def list_backends(self) -> list[BackendInfo]:
        data = await self._request("GET", "/backends")
        return [parse_backend(item) for item in data.get("devices", data.get("backends", []))]

    async def get_backend(self, backend_id: str) -> BackendInfo:
        data = await self._request("GET", f"/backends/{backend_id}/configuration")
        return parse_backend(data)

    async def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        data = await self._request("GET", f"/backends/{backend_id}/configuration")
        return parse_capabilities(data)

    async def get_backend_status(self, backend_id: str) -> dict[str, Any]:
        return await self._request("GET", f"/backends/{backend_id}/status")

    async def submit_job(self, submission: JobSubmission) -> JobRecord:
        payload = build_submission_payload(submission)
        data = await self._request("POST", "/jobs", json=payload)
        return parse_job_record(data)

    async def get_job(self, job_id: str) -> JobRecord:
        data = await self._request("GET", f"/jobs/{job_id}")
        return parse_job_record(data)

    async def get_job_result(self, job_id: str) -> ExecutionResult:
        data = await self._request("GET", f"/jobs/{job_id}/results")
        return parse_execution_result(job_id, data)

    async def cancel_job(self, job_id: str) -> JobRecord:
        data = await self._request("POST", f"/jobs/{job_id}/cancel")
        return parse_job_record(data)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()
