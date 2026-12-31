"""Unit and mocked HTTP integration tests for the OJANVU provider adapter."""

from __future__ import annotations

import httpx
import pytest
from quantum_core import (
    AuthenticationError,
    JobState,
    JobSubmission,
    RateLimitError,
)
from quantumconnect import Credentials, QuantumClient

from providers.ojanvu import AsyncOjanvuAdapter, OjanvuAdapter


def _mock_transport() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.headers.get("X-API-Key") == "invalid_secret_key":
            return httpx.Response(401, json={"error": "Invalid key invalid_secret_key"})

        if request.url.path == "/v1/auth/verify":
            return httpx.Response(200, json={"status": "ok"})
        if request.url.path == "/v1/backends":
            return httpx.Response(
                200,
                json={
                    "backends": [
                        {
                            "id": "planck-2",
                            "name": "Planck 2",
                            "architecture": "photonic_cv",
                            "available": True,
                            "capabilities": {
                                "architecture": "photonic_cv",
                                "supported_program_formats": ["openqasm3"],
                                "num_modes": 8,
                            },
                        }
                    ]
                },
            )
        if request.url.path == "/v1/jobs" and request.method == "POST":
            return httpx.Response(
                201,
                json={
                    "id": "ojv-job-1",
                    "backend_id": "planck-2",
                    "status": "queued",
                    "shots": 1000,
                },
            )
        if request.url.path == "/v1/jobs/ojv-job-1":
            return httpx.Response(
                200,
                json={
                    "id": "ojv-job-1",
                    "backend_id": "planck-2",
                    "status": "completed",
                    "shots": 1000,
                },
            )
        if request.url.path == "/v1/jobs/ojv-job-1/result":
            return httpx.Response(
                200,
                json={
                    "job_id": "ojv-job-1",
                    "backend_id": "planck-2",
                    "shots": 1000,
                    "counts": {"00": 600, "11": 400},
                },
            )
        if request.url.path == "/v1/backends/rate-limited":
            return httpx.Response(429, json={"error": "Too many requests"})
        return httpx.Response(404, json={"error": "Not found"})

    return httpx.MockTransport(handler)


def test_ojanvu_backend_discovery_and_job_flow() -> None:
    creds = Credentials(api_key="valid_key_1234")
    http_client = httpx.Client(
        base_url="https://api.ojanvu.com/v1",
        headers={"X-API-Key": "valid_key_1234"},
        transport=_mock_transport(),
    )
    adapter = OjanvuAdapter(credentials=creds, http_client=http_client)
    client = QuantumClient(provider="ojanvu", adapter=adapter, auto_authenticate=True)

    backends = client.backends()
    assert len(backends) == 1
    assert backends[0].backend_id == "planck-2"
    assert backends[0].capabilities.num_modes == 8
    assert backends[0].capabilities.max_shots is None

    job = client.submit_job(
        JobSubmission(
            program="OPENQASM 3.0;",
            program_format="openqasm3",
            backend_id="planck-2",
            shots=1000,
        )
    )
    assert job.status == JobState.QUEUED

    done = client.get_job(job.job_id)
    assert done.status == JobState.COMPLETED

    res = client.get_job_result(job.job_id)
    assert res.counts == {"00": 600, "11": 400}
    assert res.probabilities is None
    assert res.raw_response["counts"]["00"] == 600


def test_ojanvu_invalid_key_masks_secret() -> None:
    secret = "invalid_secret_key"
    creds = Credentials(api_key=secret)
    http_client = httpx.Client(
        base_url="https://api.ojanvu.com/v1",
        headers={"X-API-Key": secret},
        transport=_mock_transport(),
    )
    adapter = OjanvuAdapter(credentials=creds, http_client=http_client)
    with pytest.raises(AuthenticationError) as exc_info:
        adapter.authenticate()
    assert secret not in str(exc_info.value)


def test_ojanvu_rate_limit_mapped() -> None:
    creds = Credentials(api_key="valid_key_1234")
    http_client = httpx.Client(
        base_url="https://api.ojanvu.com/v1",
        headers={"X-API-Key": "valid_key_1234"},
        transport=_mock_transport(),
    )
    adapter = OjanvuAdapter(credentials=creds, http_client=http_client)
    with pytest.raises(RateLimitError):
        adapter.get_backend("rate-limited")


@pytest.mark.asyncio
async def test_ojanvu_async_adapter() -> None:
    creds = Credentials(api_key="valid_key_1234")
    async_client = httpx.AsyncClient(
        base_url="https://api.ojanvu.com/v1",
        headers={"X-API-Key": "valid_key_1234"},
        transport=_mock_transport(),
    )
    adapter = AsyncOjanvuAdapter(credentials=creds, http_client=async_client)
    await adapter.authenticate()
    backends = await adapter.list_backends()
    assert backends[0].backend_id == "planck-2"
    await async_client.aclose()
