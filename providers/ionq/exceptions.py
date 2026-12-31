"""IonQ provider-specific exceptions."""

from quantum_core import ProviderError


class IonqProviderError(ProviderError):
    """Base exception for IonQ adapter errors."""
