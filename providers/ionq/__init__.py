"""IonQ provider package for Quorix."""

from quantumconnect import register_provider

from .adapter import AsyncIonqAdapter, IonqAdapter

register_provider("ionq", IonqAdapter, AsyncIonqAdapter, overwrite=True)

__all__ = ["AsyncIonqAdapter", "IonqAdapter"]
