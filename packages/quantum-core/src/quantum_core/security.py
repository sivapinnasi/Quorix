"""Security helpers for credential masking and log sanitization."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

DEFAULT_SENSITIVE_KEYS = frozenset(
    {
        "api_key",
        "apikey",
        "token",
        "access_token",
        "refresh_token",
        "secret",
        "password",
        "authorization",
        "x-api-key",
    }
)


def mask_secret(secret: str | None, visible_chars: int = 4) -> str:
    """Mask a secret string so only a short suffix (or asterisks) is visible."""
    if not secret:
        return "***"
    if len(secret) <= visible_chars * 2:
        return "*" * len(secret)
    return f"{secret[:2]}***{secret[-visible_chars:]}"


def redact_mapping(
    data: Mapping[str, Any],
    sensitive_keys: frozenset[str] = DEFAULT_SENSITIVE_KEYS,
) -> dict[str, Any]:
    """Return a shallow-copied dict with sensitive keys masked."""
    redacted: dict[str, Any] = {}
    for key, value in data.items():
        if key.lower() in sensitive_keys:
            redacted[key] = mask_secret(str(value)) if value is not None else "***"
        elif isinstance(value, Mapping):
            redacted[key] = redact_mapping(value, sensitive_keys)
        else:
            redacted[key] = value
    return redacted
