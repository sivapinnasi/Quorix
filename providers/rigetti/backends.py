"""Rigetti QCS backend discovery parsing."""

from __future__ import annotations

from typing import Any

from quantum_core import BackendInfo

from .capabilities import parse_capabilities


def parse_backend(raw: dict[str, Any]) -> BackendInfo:
    """Convert raw Rigetti QPU JSON into a normalized BackendInfo."""
    backend_id = str(raw.get("id") or raw.get("quantumProcessorId") or raw["name"])
    name = str(raw.get("name") or backend_id)
    caps = parse_capabilities(raw)
    return BackendInfo(
        backend_id=backend_id,
        name=name,
        provider="rigetti",
        architecture=caps.architecture,
        capabilities=caps,
        available=raw.get("available"),
        queue_depth=raw.get("queue_depth"),
        raw_metadata=dict(raw),
    )
