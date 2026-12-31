"""Unit tests for quantum-core models, security, and exceptions."""

from __future__ import annotations

import pytest
from pydantic import ValidationError
from quantum_core import (
    AuthenticationError,
    BackendInfo,
    ExecutionResult,
    HardwareCapabilities,
    JobState,
    JobSubmission,
    QuorixError,
    mask_secret,
    redact_mapping,
)


def test_unknown_capabilities_remain_none() -> None:
    caps = HardwareCapabilities(architecture="photonic_cv", supported_program_formats=["openqasm3"])
    assert caps.max_shots is None
    assert caps.num_qubits is None
    assert caps.num_modes is None
    assert caps.supports_mid_circuit_measurement is None
    assert caps.supports_reset is None
    assert caps.supports_dynamic_circuits is None


def test_backend_info_preserves_raw_metadata() -> None:
    caps = HardwareCapabilities(architecture="photonic_cv")
    backend = BackendInfo(
        backend_id="planck-2",
        name="Planck 2",
        provider="ojanvu",
        architecture="photonic_cv",
        capabilities=caps,
        raw_metadata={"vendor_flag": True},
    )
    assert backend.available is None
    assert backend.raw_metadata["vendor_flag"] is True


def test_job_state_terminal_flags() -> None:
    assert not JobState.CREATED.is_terminal
    assert not JobState.QUEUED.is_terminal
    assert not JobState.RUNNING.is_terminal
    assert JobState.COMPLETED.is_terminal
    assert JobState.FAILED.is_terminal
    assert JobState.CANCELLED.is_terminal
    assert JobState.TIMED_OUT.is_terminal


def test_job_submission_requires_positive_shots() -> None:
    with pytest.raises(ValidationError):
        JobSubmission(
            program="OPENQASM 3.0;",
            program_format="openqasm3",
            backend_id="planck-2",
            shots=0,
        )


def test_execution_result_does_not_manufacture_probabilities() -> None:
    res = ExecutionResult(
        job_id="job-1",
        provider="ojanvu",
        backend_id="planck-2",
        counts={"00": 50},
    )
    assert res.probabilities is None


def test_secret_masking_and_exception_redaction() -> None:
    secret = "ojv_live_supersecret1234"
    masked = mask_secret(secret)
    assert "supersecret" not in masked
    assert masked.endswith("1234")

    err = AuthenticationError(f"Failed using {secret}", secret_to_mask=secret)
    assert secret not in str(err)
    assert isinstance(err, QuorixError)


def test_redact_mapping_nested() -> None:
    payload = {
        "provider": "ojanvu",
        "api_key": "secret_value_9999",
        "nested": {"token": "tok_abcd1234", "region": "eu"},
    }
    redacted = redact_mapping(payload)
    assert "secret_value" not in redacted["api_key"]
    assert "tok_abcd" not in redacted["nested"]["token"]
    assert redacted["nested"]["region"] == "eu"
