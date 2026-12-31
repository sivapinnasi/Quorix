"""Amazon Braket raw response models and state mapping."""

from __future__ import annotations

from quantum_core import JobState

BRAKET_STATE_MAP: dict[str, JobState] = {
    "created": JobState.CREATED,
    "queued": JobState.QUEUED,
    "running": JobState.RUNNING,
    "completed": JobState.COMPLETED,
    "failed": JobState.FAILED,
    "cancelling": JobState.RUNNING,
    "cancelled": JobState.CANCELLED,
}


def normalize_braket_state(provider_status: str | None) -> JobState:
    """Map an Amazon Braket quantum task status string to a normalized JobState."""
    if not provider_status:
        return JobState.CREATED
    return BRAKET_STATE_MAP.get(provider_status.lower().strip(), JobState.QUEUED)
