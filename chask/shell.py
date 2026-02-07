"""Main REPL shell for Chask."""

import asyncio
from typing import TYPE_CHECKING

from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory

from .commands import get_command
from .config import config
from .database import Database
from .models import Chat, Message
from .providers import get_provider
from .ui import Console

if TYPE_CHECKING:
    from .providers.base import BaseProvider


class Shell:
    """Main interactive shell for Chask."""

    def __init__(
        self,
        provider_name: str | None = None,
        model: str | None = None,
        continue_chat_id: int | None = None
    ) -> None:
        self.config = config
        self.db = Database(config.db_file)
        self.console = Console(markdown_enabled=config.markdown_enabled)

        if provider_name:
            self.config.provider = provider_name
        if model:
            self.config.model = model

        self.provider: "BaseProvider" = get_provider(self.config.provider)
        self.current_chat: Chat | None = None
        self.running = False

        self.session: PromptSession = PromptSession(
            history=FileHistory(str(config.history_file))
        )

        if continue_chat_id:
            self.current_chat = self.db.get_chat(continue_chat_id)

    async def run(self) -> None:
        """Run the main REPL loop."""
        self.running = True
        self.console.print_welcome()

        if self.current_chat:
            self.console.print_success(f"Continuing chat: {self.current_chat.title}")

        while self.running:
            try:
                prompt = self._get_prompt()
                user_input = await asyncio.get_event_loop().run_in_executor(
                    None, lambda: self.session.prompt(prompt)
                )

                if not user_input.strip():
                    continue

                await self._handle_input(user_input.strip())

            except KeyboardInterrupt:
                self.console.print()
                continue
            except EOFError:
                self.running = False
                self.console.print_info("Goodbye!")

    def _get_prompt(self) -> str:
        """Generate the prompt string."""
        provider = self.config.provider
        model = self.config.model
        chat_indicator = f"[{self.current_chat.id}]" if self.current_chat else "[new]"
        return f"\n{chat_indicator} {provider}/{model}> "

    async def _handle_input(self, user_input: str) -> None:
        """Handle user input - command or message."""
        if user_input.startswith("/"):
            await self._handle_command(user_input)
        else:
            await self._handle_message(user_input)

    async def _handle_command(self, user_input: str) -> None:
        """Handle a slash command."""
        parts = user_input[1:].split()
        if not parts:
            return

        cmd_name = parts[0].lower()
        args = parts[1:]

        command = get_command(cmd_name)
        if command:
            handler, _ = command
            await handler(self, args)
        else:
            self.console.print_error(f"Unknown command: /{cmd_name}. Use /help for available commands.")

    async def _handle_message(self, user_input: str) -> None:
        """Handle a chat message."""
        if not self.current_chat:
            title = user_input[:50] + "..." if len(user_input) > 50 else user_input
            self.current_chat = self.db.create_chat(
                title=title,
                provider=self.config.provider,
                model=self.config.model
            )

        self.db.add_message(self.current_chat.id, "user", user_input)

        user_msg = Message(
            id=None,
            chat_id=self.current_chat.id,
            role="user",
            content=user_input
        )
        self.current_chat.messages.append(user_msg)

        self.console.print_user_message(user_input)

        self.console.start_streaming()
        full_response = ""

        try:
            async for chunk in self.provider.send_message(
                self.current_chat.messages,
                model=self.config.model
            ):
                full_response += chunk
                self.console.update_streaming(chunk)
        except Exception as e:
            self.console.stop_streaming()
            self.console.print_error(f"Provider error: {e}")
            return

        self.console.stop_streaming()

        if full_response:
            self.db.add_message(self.current_chat.id, "assistant", full_response)
            assistant_msg = Message(
                id=None,
                chat_id=self.current_chat.id,
                role="assistant",
                content=full_response
            )
            self.current_chat.messages.append(assistant_msg)
