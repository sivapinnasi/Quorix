"""Rigetti QCS provider package for Quorix."""

from quantumconnect import register_provider

from .adapter import AsyncRigettiAdapter, RigettiAdapter

register_provider("rigetti", RigettiAdapter, AsyncRigettiAdapter, overwrite=True)

__all__ = ["AsyncRigettiAdapter", "RigettiAdapter"]
