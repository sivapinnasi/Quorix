"""Shared Pydantic models for hardware, capabilities, jobs, and results."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class JobState(str, Enum):
    """Normalized quantum job lifecycle states."""

    CREATED = "CREATED"
    VALIDATING = "VALIDATING"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    TIMED_OUT = "TIMED_OUT"

    @property
    def is_terminal(self) -> bool:
        """Return True if the job state is terminal."""
        return self in {
            JobState.COMPLETED,
            JobState.FAILED,
            JobState.CANCELLED,
            JobState.TIMED_OUT,
        }


class HardwareCapabilities(BaseModel):
    """Hardware capability descriptor; unknown properties remain None."""

    model_config = ConfigDict(extra="allow")

    architecture: str
    supported_program_formats: list[str] = Field(default_factory=list)
    measurement_types: list[str] = Field(default_factory=list)
    native_operations: list[str] = Field(default_factory=list)
    max_shots: int | None = None
    num_qubits: int | None = None
    num_modes: int | None = None
    supports_mid_circuit_measurement: bool | None = None
    supports_reset: bool | None = None
    supports_dynamic_circuits: bool | None = None


class BackendInfo(BaseModel):
    """Normalized quantum backend descriptor."""

    model_config = ConfigDict(frozen=False)

    backend_id: str
    name: str
    provider: str
    architecture: str
    capabilities: HardwareCapabilities
    available: bool | None = None
    queue_depth: int | None = None
    raw_metadata: dict[str, Any] = Field(default_factory=dict)


class QueueStatus(BaseModel):
    """Optional backend queue status."""

    backend_id: str
    pending_jobs: int | None = None
    estimated_wait_seconds: float | None = None
    raw_status: dict[str, Any] = Field(default_factory=dict)


class JobSubmission(BaseModel):
    """Normalized job submission payload."""

    program: str
    program_format: str
    backend_id: str
    shots: int = Field(gt=0)
    label: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class JobRecord(BaseModel):
    """Normalized quantum job state record."""

    job_id: str
    provider: str
    backend_id: str
    status: JobState
    provider_status: str | None = None
    shots: int | None = None
    submitted_at: datetime | None = None
    completed_at: datetime | None = None
    error: str | None = None
    raw_metadata: dict[str, Any] = Field(default_factory=dict)


class ExecutionResult(BaseModel):
    """Normalized quantum execution result."""

    job_id: str
    provider: str
    backend_id: str
    counts: dict[str, int] | None = None
    probabilities: dict[str, float] | None = None
    shots: int | None = None
    raw_response: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
