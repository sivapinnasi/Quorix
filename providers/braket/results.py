"""Amazon Braket execution result parsing."""

from __future__ import annotations

from typing import Any

from quantum_core import ExecutionResult


def parse_execution_result(job_id: str, raw: dict[str, Any]) -> ExecutionResult:
    """Parse raw Braket result JSON without fabricating missing probabilities."""
    return ExecutionResult(
        job_id=str(raw.get("quantumTaskArn") or raw.get("job_id") or job_id),
        provider="braket",
        backend_id=str(raw.get("deviceArn") or raw.get("backend_id") or ""),
        counts=raw.get("measurementCounts") or raw.get("counts"),
        probabilities=raw.get("measurementProbabilities") or raw.get("probabilities"),
        shots=raw.get("shots"),
        raw_response=dict(raw),
        metadata=dict(raw.get("metadata") or {}),
    )
