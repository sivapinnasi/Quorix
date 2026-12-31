"""Unit and mocked HTTP integration tests for the Amazon Braket provider adapter."""

from __future__ import annotations

import httpx
import pytest
from quantum_core import AuthenticationError, JobState, JobSubmission
from quantumconnect import Credentials, QuantumClient

from providers.braket import AsyncBraketAdapter, BraketAdapter


def _mock_transport() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.headers.get("X-API-Key") == "bad_braket_key":
            return httpx.Response(403, json={"error": "Forbidden bad_braket_key"})

        if request.url.path == "/devices" and request.method == "POST":
            return httpx.Response(
                200,
                json={
                    "devices": [
                        {
                            "deviceArn": "arn:aws:braket:us-east-1::device/qpu/ionq/Aria-1",
                            "deviceName": "Aria 1",
                            "deviceStatus": "ONLINE",
                            "deviceCapabilities": {"architecture": "trapped_ion", "qubitCount": 25},
                        }
                    ]
                },
            )
        if request.url.path == "/quantum-task" and request.method == "POST":
            return httpx.Response(
                201,
                json={
                    "quantumTaskArn": "arn:aws:braket:us-east-1:123:quantum-task/task-1",
                    "deviceArn": "arn:aws:braket:us-east-1::device/qpu/ionq/Aria-1",
                    "status": "QUEUED",
                    "shots": 200,
                },
            )
        if request.url.path == "/quantum-task/task-1":
            return httpx.Response(
                200,
                json={
                    "quantumTaskArn": "task-1",
                    "deviceArn": "arn:aws:braket:us-east-1::device/qpu/ionq/Aria-1",
                    "status": "COMPLETED",
                },
            )
        if request.url.path == "/quantum-task/task-1/result":
            return httpx.Response(
                200,
                json={
                    "quantumTaskArn": "task-1",
                    "deviceArn": "arn:aws:braket:us-east-1::device/qpu/ionq/Aria-1",
                    "measurementCounts": {"0": 110, "1": 90},
                },
            )
        return httpx.Response(404, json={"error": "Not found"})

    return httpx.MockTransport(handler)


def test_braket_discovery_and_execution() -> None:
    creds = Credentials(api_key="valid_braket_key")
    http_client = httpx.Client(
        base_url="https://braket.us-east-1.amazonaws.com",
        headers={"X-API-Key": "valid_braket_key"},
        transport=_mock_transport(),
    )
    adapter = BraketAdapter(credentials=creds, http_client=http_client)
    client = QuantumClient(provider="braket", adapter=adapter, auto_authenticate=True)

    backends = client.backends()
    assert backends[0].name == "Aria 1"
    assert backends[0].available is True
    assert backends[0].capabilities.num_qubits == 25

    job = client.submit_job(
        JobSubmission(
            program="OPENQASM 3.0;",
            program_format="openqasm3",
            backend_id=backends[0].backend_id,
            shots=200,
        )
    )
    assert job.status == JobState.QUEUED
    assert client.get_job("task-1").status == JobState.COMPLETED
    res = client.get_job_result("task-1")
    assert res.counts == {"0": 110, "1": 90}


def test_braket_invalid_key_masks_secret() -> None:
    secret = "bad_braket_key"
    creds = Credentials(api_key=secret)
    http_client = httpx.Client(
        base_url="https://braket.us-east-1.amazonaws.com",
        headers={"X-API-Key": secret},
        transport=_mock_transport(),
    )
    adapter = BraketAdapter(credentials=creds, http_client=http_client)
    with pytest.raises(AuthenticationError) as exc_info:
        adapter.authenticate()
    assert secret not in str(exc_info.value)


@pytest.mark.asyncio
async def test_braket_async_adapter() -> None:
    creds = Credentials(api_key="valid_braket_key")
    async_client = httpx.AsyncClient(
        base_url="https://braket.us-east-1.amazonaws.com",
        headers={"X-API-Key": "valid_braket_key"},
        transport=_mock_transport(),
    )
    adapter = AsyncBraketAdapter(credentials=creds, http_client=async_client)
    backends = await adapter.list_backends()
    assert backends[0].name == "Aria 1"
    await async_client.aclose()
