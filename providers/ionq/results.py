"""IonQ execution result parsing."""

from __future__ import annotations

from typing import Any

from quantum_core import ExecutionResult


def parse_execution_result(job_id: str, raw: dict[str, Any]) -> ExecutionResult:
    """Parse raw IonQ result JSON without fabricating missing counts/probabilities."""
    return ExecutionResult(
        job_id=str(raw.get("id") or raw.get("job_id") or job_id),
        provider="ionq",
        backend_id=str(raw.get("target") or raw.get("backend_id") or ""),
        counts=raw.get("counts"),
        probabilities=raw.get("probabilities"),
        shots=raw.get("shots"),
        raw_response=dict(raw),
        metadata=dict(raw.get("metadata") or {}),
    )
