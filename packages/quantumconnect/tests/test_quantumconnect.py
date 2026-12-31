"""Unit tests for quantumconnect auth, registry, and clients."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from quantum_core import (
    AsyncProviderAdapter,
    AuthenticationError,
    BackendInfo,
    ExecutionResult,
    HardwareCapabilities,
    JobRecord,
    JobState,
    JobSubmission,
    ProviderAdapter,
)
from quantumconnect import (
    AsyncQuantumClient,
    Credentials,
    ProviderRegistry,
    QuantumClient,
    resolve_credentials,
)


class _DummySyncAdapter(ProviderAdapter):
    provider_name = "dummy"

    def __init__(self, **_: object) -> None:
        self.authenticated = False

    def authenticate(self) -> None:
        self.authenticated = True

    def list_backends(self) -> list[BackendInfo]:
        return [
            BackendInfo(
                backend_id="qpu-1",
                name="QPU 1",
                provider="dummy",
                architecture="gate_based",
                capabilities=HardwareCapabilities(architecture="gate_based", num_qubits=5),
            )
        ]

    def get_backend(self, backend_id: str) -> BackendInfo:
        return self.list_backends()[0]

    def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        return self.list_backends()[0].capabilities

    def submit_job(self, submission: JobSubmission) -> JobRecord:
        return JobRecord(
            job_id="job-123",
            provider="dummy",
            backend_id=submission.backend_id,
            status=JobState.QUEUED,
            shots=submission.shots,
        )

    def get_job(self, job_id: str) -> JobRecord:
        return JobRecord(
            job_id=job_id,
            provider="dummy",
            backend_id="qpu-1",
            status=JobState.COMPLETED,
        )

    def get_job_result(self, job_id: str) -> ExecutionResult:
        return ExecutionResult(
            job_id=job_id,
            provider="dummy",
            backend_id="qpu-1",
            counts={"0": 100},
            shots=100,
        )


class _DummyAsyncAdapter(AsyncProviderAdapter):
    provider_name = "dummy"

    def __init__(self, **_: object) -> None:
        self.closed = False

    async def authenticate(self) -> None:
        return None

    async def list_backends(self) -> list[BackendInfo]:
        return [
            BackendInfo(
                backend_id="qpu-1",
                name="QPU 1",
                provider="dummy",
                architecture="gate_based",
                capabilities=HardwareCapabilities(architecture="gate_based"),
            )
        ]

    async def get_backend(self, backend_id: str) -> BackendInfo:
        return (await self.list_backends())[0]

    async def get_capabilities(self, backend_id: str) -> HardwareCapabilities:
        return (await self.list_backends())[0].capabilities

    async def submit_job(self, submission: JobSubmission) -> JobRecord:
        return JobRecord(
            job_id="job-async-1",
            provider="dummy",
            backend_id=submission.backend_id,
            status=JobState.QUEUED,
        )

    async def get_job(self, job_id: str) -> JobRecord:
        return JobRecord(
            job_id=job_id,
            provider="dummy",
            backend_id="qpu-1",
            status=JobState.COMPLETED,
        )

    async def get_job_result(self, job_id: str) -> ExecutionResult:
        return ExecutionResult(
            job_id=job_id,
            provider="dummy",
            backend_id="qpu-1",
            counts={"1": 10},
        )

    async def aclose(self) -> None:
        self.closed = True


def test_credentials_repr_masks_secret() -> None:
    creds = Credentials(api_key="ojv_secret_9876")
    text = repr(creds)
    assert "ojv_secret" not in text
    assert "9876" in text


def test_resolve_credentials_env_and_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("QUORIX_OJANVU_API_KEY", "env_key_1234")
    creds = resolve_credentials("ojanvu")
    assert creds.api_key == "env_key_1234"
    monkeypatch.delenv("QUORIX_OJANVU_API_KEY")

    cfg = tmp_path / "creds.json"
    cfg.write_text(json.dumps({"ojanvu": {"token": "file_tok_5678"}}), encoding="utf-8")
    file_creds = resolve_credentials("ojanvu", config_path=cfg)
    assert file_creds.token == "file_tok_5678"


def test_resolve_credentials_missing_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("QUORIX_OJANVU_API_KEY", raising=False)
    monkeypatch.delenv("OJANVU_API_KEY", raising=False)
    with pytest.raises(AuthenticationError):
        resolve_credentials("ojanvu", config_path=tmp_path / "missing.json")


def test_sync_client_and_registry() -> None:
    reg = ProviderRegistry()
    reg.register("dummy", _DummySyncAdapter, _DummyAsyncAdapter)
    client = QuantumClient(provider="dummy", api_key="k12345678", registry=reg)
    backends = client.backends()
    assert len(backends) == 1
    assert backends[0].backend_id == "qpu-1"


@pytest.mark.asyncio
async def test_async_client_context_manager() -> None:
    reg = ProviderRegistry()
    reg.register("dummy", _DummySyncAdapter, _DummyAsyncAdapter)
    async with AsyncQuantumClient(provider="dummy", api_key="k12345678", registry=reg) as client:
        backends = await client.backends()
        assert backends[0].backend_id == "qpu-1"
    assert client.adapter.closed  # type: ignore[attr-defined]
