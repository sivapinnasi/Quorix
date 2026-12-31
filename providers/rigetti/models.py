"""Rigetti QCS raw response models and state mapping."""

from __future__ import annotations

from quantum_core import JobState

RIGETTI_STATE_MAP: dict[str, JobState] = {
    "queued": JobState.QUEUED,
    "pending": JobState.QUEUED,
    "running": JobState.RUNNING,
    "succeeded": JobState.COMPLETED,
    "completed": JobState.COMPLETED,
    "failed": JobState.FAILED,
    "cancelled": JobState.CANCELLED,
    "canceled": JobState.CANCELLED,
}


def normalize_rigetti_state(provider_status: str | None) -> JobState:
    """Map a Rigetti QCS status string to a normalized JobState."""
    if not provider_status:
        return JobState.CREATED
    return RIGETTI_STATE_MAP.get(provider_status.lower().strip(), JobState.QUEUED)
