"""OJANVU execution result parsing."""

from __future__ import annotations

from typing import Any

from quantum_core import ExecutionResult


def parse_execution_result(job_id: str, raw: dict[str, Any]) -> ExecutionResult:
    """Parse raw OJANVU result JSON without fabricating missing probabilities."""
    return ExecutionResult(
        job_id=str(raw.get("job_id") or raw.get("id") or job_id),
        provider="ojanvu",
        backend_id=str(raw.get("backend_id") or raw.get("backend") or ""),
        counts=raw.get("counts"),
        probabilities=raw.get("probabilities"),
        shots=raw.get("shots"),
        raw_response=dict(raw),
        metadata=dict(raw.get("metadata") or {}),
    )
