"""Base command utilities for Chask."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..shell import Shell


def parse_int(value: str, default: int | None = None) -> int | None:
    """Parse an integer from a string."""
    try:
        return int(value)
    except ValueError:
        return default
