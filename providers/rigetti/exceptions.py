"""Rigetti QCS provider-specific exceptions."""

from quantum_core import ProviderError


class RigettiProviderError(ProviderError):
    """Base exception for Rigetti QCS adapter errors."""
