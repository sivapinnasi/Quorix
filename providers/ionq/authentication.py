"""IonQ authentication helpers."""

from __future__ import annotations

import os

from quantumconnect import Credentials

DEFAULT_IONQ_BASE_URL = "https://api.ionq.co/v0.3"


def resolve_base_url(base_url: str | None = None) -> str:
    """Resolve IonQ API base URL."""
    return (base_url or os.getenv("QUORIX_IONQ_BASE_URL") or DEFAULT_IONQ_BASE_URL).rstrip("/")


def build_auth_headers(credentials: Credentials) -> dict[str, str]:
    """Build authentication headers for IonQ HTTP requests."""
    if credentials.api_key:
        headers = {"Authorization": f"apiKey {credentials.api_key}"}
    elif credentials.token:
        headers = {"Authorization": f"Bearer {credentials.token}"}
    else:
        headers = credentials.get_headers()
    headers.setdefault("Accept", "application/json")
    return headers
