"""Provider adapter registration system for quantumconnect."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from quantum_core import AsyncProviderAdapter, ProviderAdapter, QuorixError


@dataclass(frozen=True)
class ProviderRegistration:
    """Registered sync and optional async adapter classes for a provider."""

    name: str
    sync_adapter: type[ProviderAdapter]
    async_adapter: type[AsyncProviderAdapter] | None = None


class ProviderRegistry:
    """In-memory registry mapping provider names to adapter factories."""

    def __init__(self) -> None:
        self._providers: dict[str, ProviderRegistration] = {}

    def register(
        self,
        name: str,
        sync_adapter: type[ProviderAdapter],
        async_adapter: type[AsyncProviderAdapter] | None = None,
        *,
        overwrite: bool = False,
    ) -> None:
        key = name.lower().strip()
        if not key:
            raise QuorixError("Provider name cannot be empty.")
        if key in self._providers and not overwrite:
            raise QuorixError(f"Provider '{key}' is already registered.")
        self._providers[key] = ProviderRegistration(
            name=key,
            sync_adapter=sync_adapter,
            async_adapter=async_adapter,
        )

    def get(self, name: str) -> ProviderRegistration:
        key = name.lower().strip()
        if key not in self._providers:
            available = ", ".join(sorted(self._providers)) or "none"
            raise QuorixError(
                f"Unknown provider '{name}'. Registered providers: {available}."
            )
        return self._providers[key]

    def list_providers(self) -> list[str]:
        return sorted(self._providers)

    def create_sync_adapter(self, name: str, **kwargs: Any) -> ProviderAdapter:
        reg = self.get(name)
        return reg.sync_adapter(**kwargs)

    def create_async_adapter(self, name: str, **kwargs: Any) -> AsyncProviderAdapter:
        reg = self.get(name)
        if reg.async_adapter is None:
            raise QuorixError(f"Provider '{name}' does not have an async adapter registered.")
        return reg.async_adapter(**kwargs)


default_registry = ProviderRegistry()


def register_provider(
    name: str,
    sync_adapter: type[ProviderAdapter],
    async_adapter: type[AsyncProviderAdapter] | None = None,
    *,
    overwrite: bool = False,
) -> None:
    """Register a provider adapter on the global default registry."""
    default_registry.register(
        name=name,
        sync_adapter=sync_adapter,
        async_adapter=async_adapter,
        overwrite=overwrite,
    )
