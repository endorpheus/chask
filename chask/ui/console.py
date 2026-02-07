"""Rich console wrapper for Chask."""

from typing import Iterator

from rich.console import Console as RichConsole
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.spinner import Spinner
from rich.style import Style
from rich.table import Table
from rich.text import Text
from rich.theme import Theme


CHASK_THEME = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "user": "bold blue",
    "assistant": "bold green",
    "command": "bold magenta",
    "dim": "dim",
})


class Console:
    """Rich console wrapper for terminal UI."""

    def __init__(self, markdown_enabled: bool = True) -> None:
        self.console = RichConsole(theme=CHASK_THEME)
        self.markdown_enabled = markdown_enabled
        self._live: Live | None = None
        self._response_text = ""

    def print(self, *args, **kwargs) -> None:
        """Print to console."""
        self.console.print(*args, **kwargs)

    def print_welcome(self) -> None:
        """Print welcome panel."""
        welcome_text = Text()
        welcome_text.append("Chask", style="bold cyan")
        welcome_text.append(" - Terminal AI Chat\n\n", style="dim")
        welcome_text.append("Type a message to chat, or use ", style="dim")
        welcome_text.append("/help", style="command")
        welcome_text.append(" for commands.\n", style="dim")
        welcome_text.append("Press ", style="dim")
        welcome_text.append("Ctrl+C", style="bold")
        welcome_text.append(" or type ", style="dim")
        welcome_text.append("/exit", style="command")
        welcome_text.append(" to quit.", style="dim")

        panel = Panel(
            welcome_text,
            border_style="cyan",
            padding=(1, 2),
        )
        self.print(panel)

    def print_user_message(self, message: str) -> None:
        """Print a user message."""
        self.print()
        self.print(Text("You:", style="user"))
        self.print(Text(message, style="dim"))
        self.print()

    def print_assistant_message(self, message: str) -> None:
        """Print an assistant message with optional markdown."""
        self.print(Text("Assistant:", style="assistant"))
        if self.markdown_enabled:
            self.print(Markdown(message))
        else:
            self.print(message)
        self.print()

    def start_streaming(self) -> None:
        """Start a live streaming display."""
        self._response_text = ""
        self.print(Text("Assistant:", style="assistant"))
        self._live = Live(
            Spinner("dots", text="Thinking..."),
            console=self.console,
            refresh_per_second=10
        )
        self._live.start()

    def update_streaming(self, chunk: str) -> None:
        """Update the streaming display with a new chunk."""
        if self._live:
            self._response_text += chunk
            if self.markdown_enabled:
                self._live.update(Markdown(self._response_text))
            else:
                self._live.update(Text(self._response_text))

    def stop_streaming(self) -> str:
        """Stop streaming and return the full response."""
        if self._live:
            self._live.stop()
            self._live = None
        self.print()
        return self._response_text

    def print_error(self, message: str) -> None:
        """Print an error message."""
        self.print(Text(f"Error: {message}", style="error"))

    def print_warning(self, message: str) -> None:
        """Print a warning message."""
        self.print(Text(f"Warning: {message}", style="warning"))

    def print_info(self, message: str) -> None:
        """Print an info message."""
        self.print(Text(message, style="info"))

    def print_success(self, message: str) -> None:
        """Print a success message."""
        self.print(Text(message, style="success"))

    def print_table(
        self,
        title: str,
        columns: list[str],
        rows: list[list[str]],
        show_header: bool = True
    ) -> None:
        """Print a formatted table."""
        table = Table(title=title, show_header=show_header)
        for col in columns:
            table.add_column(col)
        for row in rows:
            table.add_row(*row)
        self.print(table)

    def print_chat_list(self, chats: list, page: int, total: int, per_page: int) -> None:
        """Print a list of chats."""
        if not chats:
            self.print_info("No chats found.")
            return

        table = Table(title=f"Chats (Page {page})")
        table.add_column("ID", style="cyan", width=6)
        table.add_column("Title", style="white")
        table.add_column("Provider", style="magenta")
        table.add_column("Updated", style="dim")

        for chat in chats:
            table.add_row(
                str(chat.id),
                chat.title[:40] + "..." if len(chat.title) > 40 else chat.title,
                f"{chat.provider}/{chat.model}",
                chat.updated_at.strftime("%Y-%m-%d %H:%M")
            )

        self.print(table)

        total_pages = (total + per_page - 1) // per_page
        if total_pages > 1:
            self.print_info(f"Page {page} of {total_pages}. Use /list <page> to navigate.")

    def print_search_results(self, results: list) -> None:
        """Print search results."""
        if not results:
            self.print_info("No results found.")
            return

        table = Table(title="Search Results")
        table.add_column("ID", style="cyan", width=6)
        table.add_column("Title", style="white")
        table.add_column("Snippet", style="dim")

        for chat, snippet in results:
            table.add_row(
                str(chat.id),
                chat.title[:30] + "..." if len(chat.title) > 30 else chat.title,
                snippet[:50] + "..." if len(snippet) > 50 else snippet
            )

        self.print(table)

    def print_providers(self, providers: dict, current: str) -> None:
        """Print available providers."""
        table = Table(title="Available Providers")
        table.add_column("Name", style="cyan")
        table.add_column("Models", style="white")
        table.add_column("Status", style="green")

        for name, provider in providers.items():
            info = provider.info
            status = "* Active" if name == current else ""
            models = ", ".join(info.models[:3])
            if len(info.models) > 3:
                models += f" (+{len(info.models) - 3} more)"
            table.add_row(name, models, status)

        self.print(table)

    def print_help(self, commands: dict) -> None:
        """Print help information."""
        table = Table(title="Available Commands")
        table.add_column("Command", style="command")
        table.add_column("Description", style="white")

        for cmd, desc in commands.items():
            table.add_row(cmd, desc)

        self.print(table)
        self.print()
        self.print_info("Type any message to chat with the AI.")

    def clear(self) -> None:
        """Clear the console."""
        self.console.clear()
