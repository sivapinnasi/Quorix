"""Abstract provider adapter contracts for synchronous and asynchronous execution."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from quantum_core.exceptions import UnsupportedOperationError
from quantum_core.models import (
    BackendInfo,
    ExecutionResult,
    HardwareCapabilities,
    JobRecord,
    JobSubmission,
    QueueStatus,
)


class ProviderAdapter(ABC):
    """Synchronous provider adapter contract."""

    provider_name: str = ""
    supports_cancel: bool = False
    supports_cost_estimation: bool = False
    supports_queue_status: bool = False
    supports_backend_status: bool = False

    @abstractmethod
    def authenticate(self) -> None:
        """Validate credentials with the provider."""

    @abstractmethod
    def list_backends(self) -> list[BackendInfo]:
        """List available backends."""

    @abstractmethod
    def get_backend(self, backend_id: str) -> BackendInfo:
        """Retrieve a specific backend by ID or name."""

    @abstractmethod
    def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        """Retrieve capability descriptor for a backend."""

    @abstractmethod
    def submit_job(self, submission: JobSubmission) -> JobRecord:
        """Submit a quantum job for execution."""

    @abstractmethod
    def get_job(self, job_id: str) -> JobRecord:
        """Fetch current status of a submitted job."""

    @abstractmethod
    def get_job_result(self, job_id: str) -> ExecutionResult:
        """Fetch execution results for a completed job."""

    def cancel_job(self, job_id: str) -> JobRecord:
        """Cancel a queued or running job if supported."""
        raise UnsupportedOperationError(
            f"Provider '{self.provider_name}' does not support cancel_job()."
        )

    def estimate_cost(self, submission: JobSubmission) -> dict[str, Any]:
        """Estimate execution cost if supported."""
        raise UnsupportedOperationError(
            f"Provider '{self.provider_name}' does not support estimate_cost()."
        )

    def get_queue_status(self, backend_id: str) -> QueueStatus:
        """Fetch backend queue status if supported."""
        raise UnsupportedOperationError(
            f"Provider '{self.provider_name}' does not support get_queue_status()."
        )

    def get_backend_status(self, backend_id: str) -> dict[str, Any]:
        """Fetch backend availability status if supported."""
        raise UnsupportedOperationError(
            f"Provider '{self.provider_name}' does not support get_backend_status()."
        )


class AsyncProviderAdapter(ABC):
    """Asynchronous provider adapter contract."""

    provider_name: str = ""
    supports_cancel: bool = False
    supports_cost_estimation: bool = False
    supports_queue_status: bool = False
    supports_backend_status: bool = False

    @abstractmethod
    async def authenticate(self) -> None:
        """Validate credentials with the provider."""

    @abstractmethod
    async def list_backends(self) -> list[BackendInfo]:
        """List available backends."""

    @abstractmethod
    async def get_backend(self, backend_id: str) -> BackendInfo:
        """Retrieve a specific backend by ID or name."""

    @abstractmethod
    async def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        """Retrieve capability descriptor for a backend."""

    @abstractmethod
    async def submit_job(self, submission: JobSubmission) -> JobRecord:
        """Submit a quantum job for execution."""

    @abstractmethod
    async def get_job(self, job_id: str) -> JobRecord:
        """Fetch current status of a submitted job."""

    @abstractmethod
    async def get_job_result(self, job_id: str) -> ExecutionResult:
        """Fetch execution results for a completed job."""

    async def cancel_job(self, job_id: str) -> JobRecord:
        """Cancel a queued or running job if supported."""
        raise UnsupportedOperationError(
            f"Provider '{self.provider_name}' does not support cancel_job()."
        )

    async def estimate_cost(self, submission: JobSubmission) -> dict[str, Any]:
        """Estimate execution cost if supported."""
        raise UnsupportedOperationError(
            f"Provider '{self.provider_name}' does not support estimate_cost()."
        )

    async def get_queue_status(self, backend_id: str) -> QueueStatus:
        """Fetch backend queue status if supported."""
        raise UnsupportedOperationError(
            f"Provider '{self.provider_name}' does not support get_queue_status()."
        )

    async def get_backend_status(self, backend_id: str) -> dict[str, Any]:
        """Fetch backend availability status if supported."""
        raise UnsupportedOperationError(
            f"Provider '{self.provider_name}' does not support get_backend_status()."
        )

    async def aclose(self) -> None:
        """Close underlying async resources."""
        return None
