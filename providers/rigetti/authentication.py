"""Rigetti QCS authentication helpers."""

from __future__ import annotations

import os

from quantumconnect import Credentials

DEFAULT_RIGETTI_BASE_URL = "https://api.qcs.rigetti.com/v1"


def resolve_base_url(base_url: str | None = None) -> str:
    """Resolve Rigetti QCS API base URL."""
    return (base_url or os.getenv("QUORIX_RIGETTI_BASE_URL") or DEFAULT_RIGETTI_BASE_URL).rstrip(
        "/"
    )


def build_auth_headers(credentials: Credentials) -> dict[str, str]:
    """Build authentication headers for Rigetti QCS HTTP requests."""
    if credentials.token:
        headers = {"Authorization": f"Bearer {credentials.token}"}
    elif credentials.api_key:
        headers = {"Authorization": f"Bearer {credentials.api_key}"}
    else:
        headers = credentials.get_headers()
    headers.setdefault("Accept", "application/json")
    return headers
