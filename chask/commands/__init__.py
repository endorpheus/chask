"""Command registry for Chask."""

from typing import TYPE_CHECKING, Callable, Awaitable

if TYPE_CHECKING:
    from ..shell import Shell

CommandHandler = Callable[["Shell", list[str]], Awaitable[None]]

_commands: dict[str, tuple[CommandHandler, str]] = {}


def register_command(name: str, description: str):
    """Decorator to register a command handler."""
    def decorator(func: CommandHandler) -> CommandHandler:
        _commands[name] = (func, description)
        return func
    return decorator


def get_command(name: str) -> tuple[CommandHandler, str] | None:
    """Get a command handler by name."""
    return _commands.get(name)


def list_commands() -> dict[str, str]:
    """List all registered commands with descriptions."""
    return {name: desc for name, (_, desc) in _commands.items()}


from .chat import *
from .provider import *
from .export import *
from .system import *
