"""OJANVU raw response models and state mapping."""

from __future__ import annotations

from quantum_core import JobState

OJANVU_STATE_MAP: dict[str, JobState] = {
    "created": JobState.CREATED,
    "validating": JobState.VALIDATING,
    "queued": JobState.QUEUED,
    "pending": JobState.QUEUED,
    "running": JobState.RUNNING,
    "completed": JobState.COMPLETED,
    "done": JobState.COMPLETED,
    "failed": JobState.FAILED,
    "error": JobState.FAILED,
    "cancelled": JobState.CANCELLED,
    "canceled": JobState.CANCELLED,
    "timed_out": JobState.TIMED_OUT,
    "timeout": JobState.TIMED_OUT,
}


def normalize_ojanvu_state(provider_status: str | None) -> JobState:
    """Map an OJANVU native status string to a normalized JobState."""
    if not provider_status:
        return JobState.CREATED
    return OJANVU_STATE_MAP.get(provider_status.lower().strip(), JobState.QUEUED)
