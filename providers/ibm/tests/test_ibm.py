"""Unit and mocked HTTP integration tests for the IBM Quantum provider adapter."""

from __future__ import annotations

import httpx
import pytest
from quantum_core import AuthenticationError, JobState, JobSubmission
from quantumconnect import Credentials, QuantumClient

from providers.ibm import AsyncIbmAdapter, IbmAdapter


def _mock_transport() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.headers.get("Authorization") == "Bearer bad_ibm_secret":
            return httpx.Response(401, json={"error": "Invalid token bad_ibm_secret"})

        if request.url.path == "/runtime/backends":
            return httpx.Response(
                200,
                json={
                    "devices": [
                        {
                            "backend_name": "ibm_brisbane",
                            "n_qubits": 127,
                            "basis_gates": ["ecr", "id", "rz", "sx", "x"],
                            "max_shots": 100000,
                            "status": {"operational": True, "pending_jobs": 4},
                        }
                    ]
                },
            )
        if request.url.path == "/runtime/jobs" and request.method == "POST":
            return httpx.Response(
                201,
                json={
                    "id": "ibm-job-1",
                    "backend": "ibm_brisbane",
                    "status": "QUEUED",
                    "shots": 100,
                },
            )
        if request.url.path == "/runtime/jobs/ibm-job-1":
            return httpx.Response(
                200,
                json={"id": "ibm-job-1", "backend": "ibm_brisbane", "status": "COMPLETED"},
            )
        if request.url.path == "/runtime/jobs/ibm-job-1/results":
            return httpx.Response(
                200,
                json={
                    "job_id": "ibm-job-1",
                    "backend": "ibm_brisbane",
                    "shots": 100,
                    "counts": {"00": 52, "11": 48},
                },
            )
        return httpx.Response(404, json={"error": "Not found"})

    return httpx.MockTransport(handler)


def test_ibm_discovery_and_execution() -> None:
    creds = Credentials(token="valid_ibm_tok")
    http_client = httpx.Client(
        base_url="https://api.quantum.ibm.com/runtime",
        headers={"Authorization": "Bearer valid_ibm_tok"},
        transport=_mock_transport(),
    )
    adapter = IbmAdapter(credentials=creds, http_client=http_client)
    client = QuantumClient(provider="ibm", adapter=adapter, auto_authenticate=True)

    backends = client.backends()
    assert len(backends) == 1
    assert backends[0].backend_id == "ibm_brisbane"
    assert backends[0].capabilities.num_qubits == 127
    assert backends[0].queue_depth == 4
    assert backends[0].capabilities.supports_dynamic_circuits is None

    job = client.submit_job(
        JobSubmission(
            program="OPENQASM 3.0;",
            program_format="openqasm3",
            backend_id="ibm_brisbane",
            shots=100,
        )
    )
    assert job.status == JobState.QUEUED
    assert client.get_job(job.job_id).status == JobState.COMPLETED
    res = client.get_job_result(job.job_id)
    assert res.counts == {"00": 52, "11": 48}
    assert res.probabilities is None


def test_ibm_invalid_token_masks_secret() -> None:
    secret = "bad_ibm_secret"
    creds = Credentials(token=secret)
    http_client = httpx.Client(
        base_url="https://api.quantum.ibm.com/runtime",
        headers={"Authorization": f"Bearer {secret}"},
        transport=_mock_transport(),
    )
    adapter = IbmAdapter(credentials=creds, http_client=http_client)
    with pytest.raises(AuthenticationError) as exc_info:
        adapter.authenticate()
    assert secret not in str(exc_info.value)


@pytest.mark.asyncio
async def test_ibm_async_adapter() -> None:
    creds = Credentials(token="valid_ibm_tok")
    async_client = httpx.AsyncClient(
        base_url="https://api.quantum.ibm.com/runtime",
        headers={"Authorization": "Bearer valid_ibm_tok"},
        transport=_mock_transport(),
    )
    adapter = AsyncIbmAdapter(credentials=creds, http_client=async_client)
    backends = await adapter.list_backends()
    assert backends[0].backend_id == "ibm_brisbane"
    await async_client.aclose()
