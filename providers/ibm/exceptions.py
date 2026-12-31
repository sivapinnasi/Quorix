"""IBM Quantum provider-specific exceptions."""

from quantum_core import ProviderError


class IbmProviderError(ProviderError):
    """Base exception for IBM Quantum adapter errors."""
