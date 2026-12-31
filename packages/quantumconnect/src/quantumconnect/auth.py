"""Credential resolution and authentication configuration for quantumconnect."""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from quantum_core import AuthenticationError, mask_secret


@dataclass(frozen=True)
class Credentials:
    """Provider credentials container with safe repr that masks secrets."""

    api_key: str | None = None
    token: str | None = None
    auth_provider: Callable[[], dict[str, str]] | None = None

    def get_headers(self) -> dict[str, str]:
        """Build HTTP authorization headers without exposing secrets in exceptions."""
        if self.auth_provider is not None:
            return self.auth_provider()
        if self.token:
            return {"Authorization": f"Bearer {self.token}"}
        if self.api_key:
            return {"X-API-Key": self.api_key}
        return {}

    def __repr__(self) -> str:
        return (
            f"Credentials(api_key={mask_secret(self.api_key)!r}, "
            f"token={mask_secret(self.token)!r}, "
            f"custom={self.auth_provider is not None})"
        )


def resolve_credentials(
    provider: str,
    *,
    api_key: str | None = None,
    token: str | None = None,
    auth_provider: Callable[[], dict[str, str]] | None = None,
    config_path: str | Path | None = None,
) -> Credentials:
    """Resolve credentials from explicit args, environment variables, or config file."""
    if api_key or token or auth_provider:
        return Credentials(api_key=api_key, token=token, auth_provider=auth_provider)

    norm = provider.upper().replace("-", "_")
    env_key = os.getenv(f"QUORIX_{norm}_API_KEY") or os.getenv(f"{norm}_API_KEY")
    env_token = os.getenv(f"QUORIX_{norm}_TOKEN") or os.getenv(f"{norm}_TOKEN")
    if env_key or env_token:
        return Credentials(api_key=env_key, token=env_token)

    cfg_file = Path(config_path) if config_path else Path.home() / ".quorix" / "credentials.json"
    if cfg_file.is_file():
        try:
            data: dict[str, Any] = json.loads(cfg_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise AuthenticationError(
                f"Failed to read credentials config for provider '{provider}': {exc}"
            ) from exc
        provider_cfg = data.get(provider.lower(), {})
        if isinstance(provider_cfg, dict) and (
            provider_cfg.get("api_key") or provider_cfg.get("token")
        ):
            return Credentials(
                api_key=provider_cfg.get("api_key"),
                token=provider_cfg.get("token"),
            )

    raise AuthenticationError(
        f"No credentials provided for provider '{provider}'. "
        f"Pass api_key/token, set QUORIX_{norm}_API_KEY, or configure {cfg_file}."
    )
