"""Amazon Braket authentication helpers."""

from __future__ import annotations

import os

from quantumconnect import Credentials

DEFAULT_BRAKET_BASE_URL = "https://braket.us-east-1.amazonaws.com"


def resolve_base_url(base_url: str | None = None) -> str:
    """Resolve Amazon Braket endpoint URL."""
    return (base_url or os.getenv("QUORIX_BRAKET_BASE_URL") or DEFAULT_BRAKET_BASE_URL).rstrip("/")


def build_auth_headers(credentials: Credentials) -> dict[str, str]:
    """Build authentication headers for Amazon Braket HTTP requests."""
    headers = credentials.get_headers()
    headers.setdefault("Accept", "application/json")
    return headers
