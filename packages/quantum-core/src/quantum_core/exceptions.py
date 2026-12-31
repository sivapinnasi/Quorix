"""Centralized exception hierarchy for Quorix."""

from __future__ import annotations

from quantum_core.security import mask_secret


class QuorixError(Exception):
    """Base exception for all Quorix errors."""

    def __init__(self, message: str, *, secret_to_mask: str | None = None) -> None:
        if secret_to_mask:
            message = message.replace(secret_to_mask, mask_secret(secret_to_mask))
        super().__init__(message)


class AuthenticationError(QuorixError):
    """Raised when provider authentication fails or credentials are missing/invalid."""


class BackendNotFoundError(QuorixError):
    """Raised when a requested quantum backend does not exist."""


class CapabilityError(QuorixError):
    """Raised when a requested operation is incompatible with backend capabilities."""


class QuorixValidationError(QuorixError):
    """Raised when input parameters, circuits, or responses fail validation."""


class JobSubmissionError(QuorixError):
    """Raised when submitting a job to a quantum provider fails."""


class JobExecutionError(QuorixError):
    """Raised when a quantum job fails during execution."""


class RateLimitError(QuorixError):
    """Raised when a provider rate limit is exceeded."""


class ProviderTimeoutError(QuorixError):
    """Raised when a provider request or job wait exceeds its timeout."""


class ProviderError(QuorixError):
    """Raised for unexpected provider API or service failures."""


class UnsupportedOperationError(QuorixError):
    """Raised when an optional provider operation is not supported."""
