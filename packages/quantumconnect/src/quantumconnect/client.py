"""Synchronous and asynchronous QuantumClient entrypoints."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from quantum_core import (
    AsyncProviderAdapter,
    BackendInfo,
    ExecutionResult,
    HardwareCapabilities,
    JobRecord,
    JobSubmission,
    ProviderAdapter,
)

from quantumconnect.auth import Credentials, resolve_credentials
from quantumconnect.connection import ConnectionConfig
from quantumconnect.registry import ProviderRegistry, default_registry


class QuantumClient:
    """Unified synchronous client for quantum hardware providers."""

    def __init__(
        self,
        provider: str,
        *,
        api_key: str | None = None,
        token: str | None = None,
        auth_provider: Callable[[], dict[str, str]] | None = None,
        config_path: str | Path | None = None,
        connection_config: ConnectionConfig | None = None,
        registry: ProviderRegistry | None = None,
        adapter: ProviderAdapter | None = None,
        auto_authenticate: bool = False,
        **provider_kwargs: Any,
    ) -> None:
        self.provider = provider.lower().strip()
        self._registry = registry or default_registry
        self._connection_config = connection_config or ConnectionConfig()

        if adapter is not None:
            self._adapter = adapter
            self._credentials: Credentials | None = None
        else:
            self._credentials = resolve_credentials(
                self.provider,
                api_key=api_key,
                token=token,
                auth_provider=auth_provider,
                config_path=config_path,
            )
            self._adapter = self._registry.create_sync_adapter(
                self.provider,
                credentials=self._credentials,
                connection_config=self._connection_config,
                **provider_kwargs,
            )

        if auto_authenticate:
            self.authenticate()

    @property
    def adapter(self) -> ProviderAdapter:
        """Return the underlying provider adapter."""
        return self._adapter

    def authenticate(self) -> None:
        """Validate credentials with the provider."""
        self._adapter.authenticate()

    def backends(self) -> list[BackendInfo]:
        """Discover available quantum backends."""
        return self._adapter.list_backends()

    def get_backend(self, backend_id: str) -> BackendInfo:
        """Retrieve a specific backend by ID or name."""
        return self._adapter.get_backend(backend_id)

    def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        """Retrieve hardware capability descriptor for a backend."""
        return self._adapter.get_capabilities(backend_id)

    def submit_job(self, submission: JobSubmission) -> JobRecord:
        """Submit a job through the provider adapter."""
        return self._adapter.submit_job(submission)

    def get_job(self, job_id: str) -> JobRecord:
        """Retrieve job status."""
        return self._adapter.get_job(job_id)

    def get_job_result(self, job_id: str) -> ExecutionResult:
        """Retrieve job execution result."""
        return self._adapter.get_job_result(job_id)


class AsyncQuantumClient:
    """Unified asynchronous client for quantum hardware providers."""

    def __init__(
        self,
        provider: str,
        *,
        api_key: str | None = None,
        token: str | None = None,
        auth_provider: Callable[[], dict[str, str]] | None = None,
        config_path: str | Path | None = None,
        connection_config: ConnectionConfig | None = None,
        registry: ProviderRegistry | None = None,
        adapter: AsyncProviderAdapter | None = None,
        **provider_kwargs: Any,
    ) -> None:
        self.provider = provider.lower().strip()
        self._registry = registry or default_registry
        self._connection_config = connection_config or ConnectionConfig()

        if adapter is not None:
            self._adapter = adapter
            self._credentials: Credentials | None = None
        else:
            self._credentials = resolve_credentials(
                self.provider,
                api_key=api_key,
                token=token,
                auth_provider=auth_provider,
                config_path=config_path,
            )
            self._adapter = self._registry.create_async_adapter(
                self.provider,
                credentials=self._credentials,
                connection_config=self._connection_config,
                **provider_kwargs,
            )

    @property
    def adapter(self) -> AsyncProviderAdapter:
        """Return the underlying async provider adapter."""
        return self._adapter

    async def __aenter__(self) -> AsyncQuantumClient:
        await self.authenticate()
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._adapter.aclose()

    async def authenticate(self) -> None:
        await self._adapter.authenticate()

    async def backends(self) -> list[BackendInfo]:
        return await self._adapter.list_backends()

    async def get_backend(self, backend_id: str) -> BackendInfo:
        return await self._adapter.get_backend(backend_id)

    async def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        return await self._adapter.get_capabilities(backend_id)

    async def submit_job(self, submission: JobSubmission) -> JobRecord:
        return await self._adapter.submit_job(submission)

    async def get_job(self, job_id: str) -> JobRecord:
        return await self._adapter.get_job(job_id)

    async def get_job_result(self, job_id: str) -> ExecutionResult:
        return await self._adapter.get_job_result(job_id)
