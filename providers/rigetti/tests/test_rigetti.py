"""Unit and mocked HTTP integration tests for the Rigetti QCS provider adapter."""

from __future__ import annotations

import httpx
import pytest
from quantum_core import AuthenticationError, JobState, JobSubmission
from quantumconnect import Credentials, QuantumClient

from providers.rigetti import AsyncRigettiAdapter, RigettiAdapter


def _mock_transport() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.headers.get("Authorization") == "Bearer bad_rigetti_tok":
            return httpx.Response(401, json={"error": "Invalid token bad_rigetti_tok"})

        if request.url.path == "/v1/quantumProcessors":
            return httpx.Response(
                200,
                json={
                    "quantumProcessors": [
                        {
                            "id": "Ankaa-2",
                            "num_qubits": 84,
                            "available": True,
                        }
                    ]
                },
            )
        if request.url.path == "/v1/jobs" and request.method == "POST":
            return httpx.Response(
                201,
                json={"id": "qcs-job-1", "quantumProcessorId": "Ankaa-2", "status": "queued"},
            )
        if request.url.path == "/v1/jobs/qcs-job-1":
            return httpx.Response(
                200,
                json={"id": "qcs-job-1", "quantumProcessorId": "Ankaa-2", "status": "succeeded"},
            )
        if request.url.path == "/v1/jobs/qcs-job-1/result":
            return httpx.Response(
                200,
                json={
                    "job_id": "qcs-job-1",
                    "quantumProcessorId": "Ankaa-2",
                    "counts": {"01": 30, "10": 70},
                },
            )
        return httpx.Response(404, json={"error": "Not found"})

    return httpx.MockTransport(handler)


def test_rigetti_discovery_and_execution() -> None:
    creds = Credentials(token="valid_rigetti_tok")
    http_client = httpx.Client(
        base_url="https://api.qcs.rigetti.com/v1",
        headers={"Authorization": "Bearer valid_rigetti_tok"},
        transport=_mock_transport(),
    )
    adapter = RigettiAdapter(credentials=creds, http_client=http_client)
    client = QuantumClient(provider="rigetti", adapter=adapter, auto_authenticate=True)

    backends = client.backends()
    assert backends[0].backend_id == "Ankaa-2"
    assert backends[0].capabilities.num_qubits == 84

    job = client.submit_job(
        JobSubmission(
            program="DECLARE ro BIT[2];",
            program_format="quil",
            backend_id="Ankaa-2",
            shots=100,
        )
    )
    assert job.status == JobState.QUEUED
    assert client.get_job(job.job_id).status == JobState.COMPLETED
    res = client.get_job_result(job.job_id)
    assert res.counts == {"01": 30, "10": 70}


def test_rigetti_invalid_token_masks_secret() -> None:
    secret = "bad_rigetti_tok"
    creds = Credentials(token=secret)
    http_client = httpx.Client(
        base_url="https://api.qcs.rigetti.com/v1",
        headers={"Authorization": f"Bearer {secret}"},
        transport=_mock_transport(),
    )
    adapter = RigettiAdapter(credentials=creds, http_client=http_client)
    with pytest.raises(AuthenticationError) as exc_info:
        adapter.authenticate()
    assert secret not in str(exc_info.value)


@pytest.mark.asyncio
async def test_rigetti_async_adapter() -> None:
    creds = Credentials(token="valid_rigetti_tok")
    async_client = httpx.AsyncClient(
        base_url="https://api.qcs.rigetti.com/v1",
        headers={"Authorization": "Bearer valid_rigetti_tok"},
        transport=_mock_transport(),
    )
    adapter = AsyncRigettiAdapter(credentials=creds, http_client=async_client)
    backends = await adapter.list_backends()
    assert backends[0].backend_id == "Ankaa-2"
    await async_client.aclose()
