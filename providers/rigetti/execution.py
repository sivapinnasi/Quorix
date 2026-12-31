"""Rigetti QCS job submission and status parsing."""

from __future__ import annotations

from typing import Any

from quantum_core import JobRecord, JobSubmission

from .models import normalize_rigetti_state


def build_submission_payload(submission: JobSubmission) -> dict[str, Any]:
    """Serialize a JobSubmission into a Rigetti QCS job payload."""
    payload: dict[str, Any] = {
        "quantumProcessorId": submission.backend_id,
        "program": submission.program,
        "program_format": submission.program_format,
        "shots": submission.shots,
    }
    if submission.label is not None:
        payload["label"] = submission.label
    if submission.metadata:
        payload["metadata"] = submission.metadata
    return payload


def parse_job_record(raw: dict[str, Any]) -> JobRecord:
    """Parse raw Rigetti QCS job JSON into a normalized JobRecord."""
    provider_status = raw.get("status")
    return JobRecord(
        job_id=str(raw.get("id") or raw["job_id"]),
        provider="rigetti",
        backend_id=str(raw.get("quantumProcessorId") or raw.get("backend_id") or ""),
        status=normalize_rigetti_state(provider_status),
        provider_status=str(provider_status) if provider_status is not None else None,
        shots=raw.get("shots"),
        error=raw.get("error"),
        raw_metadata=dict(raw),
    )
