"""Provider registry for Chask."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .base import BaseProvider

_providers: dict[str, type["BaseProvider"]] = {}


def register_provider(name: str):
    """Decorator to register a provider class."""
    def decorator(cls: type["BaseProvider"]) -> type["BaseProvider"]:
        _providers[name] = cls
        return cls
    return decorator


def get_provider(name: str) -> "BaseProvider":
    """Get a provider instance by name."""
    if name not in _providers:
        raise ValueError(f"Unknown provider: {name}")
    return _providers[name]()


def list_providers() -> list[str]:
    """List all registered provider names."""
    return list(_providers.keys())


def get_all_providers() -> dict[str, "BaseProvider"]:
    """Get all provider instances."""
    return {name: cls() for name, cls in _providers.items()}


from .g4f_provider import G4FProvider

__all__ = [
    "register_provider",
    "get_provider",
    "list_providers",
    "get_all_providers",
    "G4FProvider",
]
