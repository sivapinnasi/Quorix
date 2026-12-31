"""Amazon Braket provider package for Quorix."""

from quantumconnect import register_provider

from .adapter import AsyncBraketAdapter, BraketAdapter

register_provider("braket", BraketAdapter, AsyncBraketAdapter, overwrite=True)

__all__ = ["AsyncBraketAdapter", "BraketAdapter"]
