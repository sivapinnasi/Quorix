"""OJANVU capability parsing without assuming unknown hardware properties."""

from __future__ import annotations

from typing import Any

from quantum_core import HardwareCapabilities


def parse_capabilities(raw: dict[str, Any]) -> HardwareCapabilities:
    """Parse provider capability payload; unknown fields remain None."""
    caps_data = raw.get("capabilities", raw)
    return HardwareCapabilities(
        architecture=str(caps_data.get("architecture") or raw.get("architecture") or "photonic_cv"),
        supported_program_formats=list(caps_data.get("supported_program_formats", [])),
        measurement_types=list(caps_data.get("measurement_types", [])),
        native_operations=list(caps_data.get("native_operations", [])),
        max_shots=caps_data.get("max_shots"),
        num_qubits=caps_data.get("num_qubits"),
        num_modes=caps_data.get("num_modes"),
        supports_mid_circuit_measurement=caps_data.get("supports_mid_circuit_measurement"),
        supports_reset=caps_data.get("supports_reset"),
        supports_dynamic_circuits=caps_data.get("supports_dynamic_circuits"),
    )
