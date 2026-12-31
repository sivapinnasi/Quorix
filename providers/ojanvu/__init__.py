"""OJANVU provider package for Quorix."""

from quantumconnect import register_provider

from .adapter import AsyncOjanvuAdapter, OjanvuAdapter

register_provider("ojanvu", OjanvuAdapter, AsyncOjanvuAdapter, overwrite=True)

__all__ = ["AsyncOjanvuAdapter", "OjanvuAdapter"]
