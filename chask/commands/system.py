"""System commands for Chask."""

from datetime import datetime
from typing import TYPE_CHECKING

from . import register_command, list_commands
from .. import __version__, __author__, __created__, __modified__

if TYPE_CHECKING:
    from ..shell import Shell


@register_command("help", "Show available commands")
async def cmd_help(shell: "Shell", args: list[str]) -> None:
    """Show help information."""
    commands = list_commands()
    formatted = {f"/{name}": desc for name, desc in commands.items()}
    shell.console.print_help(formatted)


@register_command("exit", "Exit the application")
async def cmd_exit(shell: "Shell", args: list[str]) -> None:
    """Exit the application."""
    shell.running = False
    shell.console.print_info("Goodbye!")


@register_command("quit", "Exit the application")
async def cmd_quit(shell: "Shell", args: list[str]) -> None:
    """Exit the application (alias for exit)."""
    await cmd_exit(shell, args)


@register_command("clear", "Clear the screen")
async def cmd_clear(shell: "Shell", args: list[str]) -> None:
    """Clear the screen."""
    shell.console.clear()


@register_command("about", "Show application info")
async def cmd_about(shell: "Shell", args: list[str]) -> None:
    """Show application information."""
    from rich.panel import Panel
    from rich.text import Text

    info = Text()
    info.append("Chask", style="bold cyan")
    info.append(f" v{__version__}\n\n", style="dim")
    info.append("Author: ", style="bold")
    info.append(f"{__author__}\n")
    info.append("Created: ", style="bold")
    info.append(f"{__created__}\n")
    info.append("Modified: ", style="bold")
    info.append(f"{__modified__}\n\n")
    info.append("Terminal AI chat client using free providers.\n", style="italic")
    info.append("https://github.com/endorpheus/chask", style="dim")

    shell.console.console.print(Panel(info, title="About", border_style="cyan"))
