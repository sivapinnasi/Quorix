"""IonQ raw response models and state mapping."""

from __future__ import annotations

from quantum_core import JobState

IONQ_STATE_MAP: dict[str, JobState] = {
    "submitted": JobState.QUEUED,
    "ready": JobState.QUEUED,
    "queued": JobState.QUEUED,
    "running": JobState.RUNNING,
    "completed": JobState.COMPLETED,
    "failed": JobState.FAILED,
    "canceled": JobState.CANCELLED,
    "cancelled": JobState.CANCELLED,
}


def normalize_ionq_state(provider_status: str | None) -> JobState:
    """Map an IonQ native status string to a normalized JobState."""
    if not provider_status:
        return JobState.CREATED
    return IONQ_STATE_MAP.get(provider_status.lower().strip(), JobState.QUEUED)
