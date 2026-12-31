"""Amazon Braket provider-specific exceptions."""

from quantum_core import ProviderError


class BraketProviderError(ProviderError):
    """Base exception for Amazon Braket adapter errors."""
