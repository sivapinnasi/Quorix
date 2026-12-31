"""IBM Quantum provider package for Quorix."""

from quantumconnect import register_provider

from .adapter import AsyncIbmAdapter, IbmAdapter

register_provider("ibm", IbmAdapter, AsyncIbmAdapter, overwrite=True)

__all__ = ["AsyncIbmAdapter", "IbmAdapter"]
