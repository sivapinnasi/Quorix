"""Amazon Braket backend discovery parsing."""

from __future__ import annotations

from typing import Any

from quantum_core import BackendInfo

from .capabilities import parse_capabilities


def parse_backend(raw: dict[str, Any]) -> BackendInfo:
    """Convert raw Braket device JSON into a normalized BackendInfo."""
    backend_id = str(raw.get("deviceArn") or raw.get("id") or raw["deviceName"])
    name = str(raw.get("deviceName") or raw.get("name") or backend_id)
    caps = parse_capabilities(raw)
    available = raw.get("available")
    if available is None and "deviceStatus" in raw:
        available = str(raw["deviceStatus"]).upper() == "ONLINE"
    return BackendInfo(
        backend_id=backend_id,
        name=name,
        provider="braket",
        architecture=caps.architecture,
        capabilities=caps,
        available=available,
        queue_depth=raw.get("queue_depth"),
        raw_metadata=dict(raw),
    )
