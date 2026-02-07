"""Provider management commands for Chask."""

from typing import TYPE_CHECKING

from . import register_command
from ..providers import get_provider, get_all_providers, list_providers

if TYPE_CHECKING:
    from ..shell import Shell


@register_command("provider", "Manage AI providers")
async def cmd_provider(shell: "Shell", args: list[str]) -> None:
    """Provider management command."""
    if not args:
        provider = shell.provider
        info = provider.info
        shell.console.print_info(
            f"Current provider: {info.display_name} ({info.name})"
        )
        shell.console.print_info(f"Current model: {shell.config.model}")
        shell.console.print_info(f"Available models: {', '.join(info.models)}")
        return

    subcommand = args[0].lower()

    if subcommand == "list":
        providers = get_all_providers()
        shell.console.print_providers(providers, shell.config.provider)

    elif subcommand == "set":
        if len(args) < 2:
            shell.console.print_error("Usage: /provider set <name>")
            return

        name = args[1].lower()
        available = list_providers()

        if name not in available:
            shell.console.print_error(
                f"Unknown provider: {name}. Available: {', '.join(available)}"
            )
            return

        shell.config.provider = name
        shell.provider = get_provider(name)
        shell.config.model = shell.provider.info.default_model
        shell.console.print_success(
            f"Switched to {shell.provider.info.display_name} "
            f"(model: {shell.config.model})"
        )

    elif subcommand == "model":
        if len(args) < 2:
            shell.console.print_error("Usage: /provider model <name>")
            return

        model = args[1]
        available = shell.provider.info.models

        if model not in available:
            shell.console.print_error(
                f"Unknown model: {model}. Available: {', '.join(available)}"
            )
            return

        shell.config.model = model
        shell.console.print_success(f"Switched to model: {model}")

    else:
        shell.console.print_error(
            f"Unknown subcommand: {subcommand}. Use: list, set, model"
        )
