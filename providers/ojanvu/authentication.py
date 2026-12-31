"""OJANVU authentication helpers."""

from __future__ import annotations

import os

from quantumconnect import Credentials

DEFAULT_OJANVU_BASE_URL = "https://api.ojanvu.com/v1"


def resolve_base_url(base_url: str | None = None) -> str:
    """Resolve OJANVU API base URL from argument or environment."""
    return (base_url or os.getenv("QUORIX_OJANVU_BASE_URL") or DEFAULT_OJANVU_BASE_URL).rstrip("/")


def build_auth_headers(credentials: Credentials) -> dict[str, str]:
    """Build authentication headers for OJANVU HTTP requests."""
    headers = credentials.get_headers()
    headers.setdefault("Accept", "application/json")
    return headers
