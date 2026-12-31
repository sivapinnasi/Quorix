"""Unit and mocked HTTP integration tests for the IonQ provider adapter."""

from __future__ import annotations

import httpx
import pytest
from quantum_core import AuthenticationError, JobState, JobSubmission
from quantumconnect import Credentials, QuantumClient

from providers.ionq import AsyncIonqAdapter, IonqAdapter


def _mock_transport() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.headers.get("Authorization") == "apiKey bad_ionq_key":
            return httpx.Response(401, json={"error": "Unauthorized bad_ionq_key"})

        if request.url.path == "/v0.3/backends":
            return httpx.Response(
                200,
                json={
                    "backends": [
                        {
                            "backend": "qpu.aria-1",
                            "qubits": 25,
                            "status": "available",
                        }
                    ]
                },
            )
        if request.url.path == "/v0.3/jobs" and request.method == "POST":
            return httpx.Response(
                201,
                json={"id": "ionq-job-1", "target": "qpu.aria-1", "status": "ready", "shots": 500},
            )
        if request.url.path == "/v0.3/jobs/ionq-job-1":
            return httpx.Response(
                200,
                json={"id": "ionq-job-1", "target": "qpu.aria-1", "status": "completed"},
            )
        if request.url.path == "/v0.3/jobs/ionq-job-1/results":
            return httpx.Response(
                200,
                json={
                    "id": "ionq-job-1",
                    "target": "qpu.aria-1",
                    "probabilities": {"0": 0.5, "1": 0.5},
                },
            )
        return httpx.Response(404, json={"error": "Not found"})

    return httpx.MockTransport(handler)


def test_ionq_discovery_and_execution() -> None:
    creds = Credentials(api_key="valid_ionq_key")
    http_client = httpx.Client(
        base_url="https://api.ionq.co/v0.3",
        headers={"Authorization": "apiKey valid_ionq_key"},
        transport=_mock_transport(),
    )
    adapter = IonqAdapter(credentials=creds, http_client=http_client)
    client = QuantumClient(provider="ionq", adapter=adapter, auto_authenticate=True)

    backends = client.backends()
    assert backends[0].backend_id == "qpu.aria-1"
    assert backends[0].capabilities.num_qubits == 25
    assert backends[0].available is True

    job = client.submit_job(
        JobSubmission(
            program="OPENQASM 2.0;",
            program_format="openqasm2",
            backend_id="qpu.aria-1",
            shots=500,
        )
    )
    assert job.status == JobState.QUEUED
    assert client.get_job(job.job_id).status == JobState.COMPLETED
    res = client.get_job_result(job.job_id)
    assert res.probabilities == {"0": 0.5, "1": 0.5}
    assert res.counts is None


def test_ionq_invalid_key_masks_secret() -> None:
    secret = "bad_ionq_key"
    creds = Credentials(api_key=secret)
    http_client = httpx.Client(
        base_url="https://api.ionq.co/v0.3",
        headers={"Authorization": f"apiKey {secret}"},
        transport=_mock_transport(),
    )
    adapter = IonqAdapter(credentials=creds, http_client=http_client)
    with pytest.raises(AuthenticationError) as exc_info:
        adapter.authenticate()
    assert secret not in str(exc_info.value)


@pytest.mark.asyncio
async def test_ionq_async_adapter() -> None:
    creds = Credentials(api_key="valid_ionq_key")
    async_client = httpx.AsyncClient(
        base_url="https://api.ionq.co/v0.3",
        headers={"Authorization": "apiKey valid_ionq_key"},
        transport=_mock_transport(),
    )
    adapter = AsyncIonqAdapter(credentials=creds, http_client=async_client)
    backends = await adapter.list_backends()
    assert backends[0].backend_id == "qpu.aria-1"
    await async_client.aclose()
