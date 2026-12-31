"""OJANVU provider-specific exceptions."""

from quantum_core import ProviderError


class OjanvuProviderError(ProviderError):
    """Base exception for OJANVU adapter errors."""
