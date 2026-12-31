"""Amazon Braket capability parsing without assuming unknown hardware properties."""

from __future__ import annotations

from typing import Any

from quantum_core import HardwareCapabilities


def parse_capabilities(raw: dict[str, Any]) -> HardwareCapabilities:
    """Parse Braket device capability descriptor; unknown fields remain None."""
    caps = raw.get("deviceCapabilities", raw.get("capabilities", raw))
    return HardwareCapabilities(
        architecture=str(
            caps.get("architecture") or raw.get("providerName") or "multi_architecture"
        ),
        supported_program_formats=list(
            caps.get("supported_program_formats", ["openqasm3", "braket_ir"])
        ),
        measurement_types=list(caps.get("measurement_types", [])),
        native_operations=list(caps.get("native_operations", [])),
        max_shots=caps.get("max_shots"),
        num_qubits=caps.get("qubitCount") if "qubitCount" in caps else caps.get("num_qubits"),
        num_modes=caps.get("num_modes"),
        supports_mid_circuit_measurement=caps.get("supports_mid_circuit_measurement"),
        supports_reset=caps.get("supports_reset"),
        supports_dynamic_circuits=caps.get("supports_dynamic_circuits"),
    )
