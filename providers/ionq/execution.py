"""IonQ job submission and status parsing."""

from __future__ import annotations

from typing import Any

from quantum_core import JobRecord, JobSubmission

from .models import normalize_ionq_state


def build_submission_payload(submission: JobSubmission) -> dict[str, Any]:
    """Serialize a JobSubmission into an IonQ job payload."""
    payload: dict[str, Any] = {
        "target": submission.backend_id,
        "shots": submission.shots,
        "input": {
            "format": submission.program_format,
            "program": submission.program,
        },
    }
    if submission.label is not None:
        payload["name"] = submission.label
    if submission.metadata:
        payload["metadata"] = submission.metadata
    return payload


def parse_job_record(raw: dict[str, Any]) -> JobRecord:
    """Parse raw IonQ job JSON into a normalized JobRecord."""
    provider_status = raw.get("status")
    return JobRecord(
        job_id=str(raw.get("id") or raw["job_id"]),
        provider="ionq",
        backend_id=str(raw.get("target") or raw.get("backend_id") or ""),
        status=normalize_ionq_state(provider_status),
        provider_status=str(provider_status) if provider_status is not None else None,
        shots=raw.get("shots"),
        error=raw.get("failure", {}).get("error")
        if isinstance(raw.get("failure"), dict)
        else raw.get("error"),
        raw_metadata=dict(raw),
    )
