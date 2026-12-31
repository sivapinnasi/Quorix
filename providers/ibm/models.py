"""IBM Quantum raw response models and state mapping."""

from __future__ import annotations

from quantum_core import JobState

IBM_STATE_MAP: dict[str, JobState] = {
    "queued": JobState.QUEUED,
    "validating": JobState.VALIDATING,
    "running": JobState.RUNNING,
    "completed": JobState.COMPLETED,
    "done": JobState.COMPLETED,
    "failed": JobState.FAILED,
    "error": JobState.FAILED,
    "cancelled": JobState.CANCELLED,
    "canceled": JobState.CANCELLED,
    "timed_out": JobState.TIMED_OUT,
}


def normalize_ibm_state(provider_status: str | None) -> JobState:
    """Map an IBM Quantum Runtime status string to a normalized JobState."""
    if not provider_status:
        return JobState.CREATED
    return IBM_STATE_MAP.get(provider_status.lower().strip(), JobState.QUEUED)
