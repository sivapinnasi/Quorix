"""IBM Quantum backend discovery parsing."""

from __future__ import annotations

from typing import Any

from quantum_core import BackendInfo

from .capabilities import parse_capabilities


def parse_backend(raw: dict[str, Any]) -> BackendInfo:
    """Convert raw IBM backend JSON into a normalized BackendInfo."""
    backend_id = str(raw.get("backend_name") or raw.get("id") or raw["name"])
    name = str(raw.get("name") or backend_id)
    caps = parse_capabilities(raw)
    status = raw.get("status", {})
    available = raw.get("available")
    if available is None and isinstance(status, dict) and "operational" in status:
        available = status.get("operational")
    queue_depth = raw.get("queue_depth")
    if queue_depth is None and isinstance(status, dict):
        queue_depth = status.get("pending_jobs")
    return BackendInfo(
        backend_id=backend_id,
        name=name,
        provider="ibm",
        architecture=caps.architecture,
        capabilities=caps,
        available=available,
        queue_depth=queue_depth,
        raw_metadata=dict(raw),
    )
