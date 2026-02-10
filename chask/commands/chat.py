"""Chat management commands for Chask."""

from typing import TYPE_CHECKING

from . import register_command
from .base import parse_int

if TYPE_CHECKING:
    from ..shell import Shell


@register_command("new", "Start a new chat")
async def cmd_new(shell: "Shell", args: list[str]) -> None:
    """Start a new chat session."""
    shell.current_chat = None
    shell.console.print_success("Started new chat session.")


@register_command("list", "List chats with pagination")
async def cmd_list(shell: "Shell", args: list[str]) -> None:
    """List chats with pagination."""
    page = parse_int(args[0], 1) if args else 1
    per_page = 10
    offset = (page - 1) * per_page

    chats = shell.db.list_chats(limit=per_page, offset=offset)
    total = shell.db.count_chats()

    shell.console.print_chat_list(chats, page, total, per_page)


@register_command("search", "Search chat content")
async def cmd_search(shell: "Shell", args: list[str]) -> None:
    """Search chats by content."""
    if not args:
        shell.console.print_error("Usage: /search <query>")
        return

    query = " ".join(args)
    results = shell.db.search_chats(query)
    shell.console.print_search_results(results)


@register_command("continue", "Continue an existing chat")
async def cmd_continue(shell: "Shell", args: list[str]) -> None:
    """Continue an existing chat."""
    if not args:
        shell.console.print_error("Usage: /continue <id>")
        return

    chat_id = parse_int(args[0])
    if chat_id is None:
        shell.console.print_error("Invalid chat ID.")
        return

    chat = shell.db.get_chat(chat_id)
    if not chat:
        shell.console.print_error(f"Chat {chat_id} not found.")
        return

    shell.current_chat = chat
    shell.console.print_success(f"Continuing chat: {chat.title}")

    if chat.messages:
        shell.console.print_info(f"Chat has {len(chat.messages)} messages.")
        for msg in chat.messages[-4:]:
            if msg.role == "user":
                shell.console.print_user_message(msg.content)
            else:
                shell.console.print_assistant_message(msg.content)


@register_command("rename", "Rename a chat")
async def cmd_rename(shell: "Shell", args: list[str]) -> None:
    """Rename a chat."""
    if len(args) < 2:
        shell.console.print_error("Usage: /rename <id> <new title>")
        return

    chat_id = parse_int(args[0])
    if chat_id is None:
        shell.console.print_error("Invalid chat ID.")
        return

    new_title = " ".join(args[1:])
    if shell.db.rename_chat(chat_id, new_title):
        shell.console.print_success(f"Chat {chat_id} renamed to: {new_title}")
        if shell.current_chat and shell.current_chat.id == chat_id:
            shell.current_chat.title = new_title
    else:
        shell.console.print_error(f"Chat {chat_id} not found.")


def parse_ids(args: list[str]) -> list[int]:
    """Parse multiple IDs, ranges (1-5), or 'all'."""
    ids = []
    for arg in args:
        if "-" in arg and not arg.startswith("-"):
            # Range: 1-5
            parts = arg.split("-", 1)
            start = parse_int(parts[0])
            end = parse_int(parts[1])
            if start is not None and end is not None:
                ids.extend(range(start, end + 1))
        else:
            # Single ID
            id_val = parse_int(arg)
            if id_val is not None:
                ids.append(id_val)
    return ids


@register_command("fork", "Fork a chat to branch the conversation")
async def cmd_fork(shell: "Shell", args: list[str]) -> None:
    """Fork a chat, copying all messages into a new chat."""
    if args:
        chat_id = parse_int(args[0])
        if chat_id is None:
            shell.console.print_error("Invalid chat ID.")
            return
    elif shell.current_chat:
        chat_id = shell.current_chat.id
    else:
        shell.console.print_error("No active chat. Usage: /fork [id]")
        return

    forked = shell.db.fork_chat(chat_id, shell.config.provider, shell.config.model)
    if not forked:
        shell.console.print_error(f"Chat {chat_id} not found.")
        return

    shell.current_chat = forked
    shell.console.print_success(f"Forked chat {chat_id} → new chat {forked.id}: {forked.title}")


@register_command("delete", "Delete chats (supports: /delete 1 2 3, /delete 1-5, /delete all)")
async def cmd_delete(shell: "Shell", args: list[str]) -> None:
    """Delete one or more chats."""
    if not args:
        shell.console.print_error("Usage: /delete <id> [id2...] | /delete 1-5 | /delete all")
        return

    # Handle 'all' keyword
    if args[0].lower() == "all":
        total = shell.db.count_chats()
        if total == 0:
            shell.console.print_info("No chats to delete.")
            return

        shell.console.print_warning(f"This will delete ALL {total} chats. Type 'yes' to confirm:")
        confirm = input("> ").strip().lower()
        if confirm != "yes":
            shell.console.print_info("Cancelled.")
            return

        deleted = 0
        for chat in shell.db.list_chats(limit=total):
            if shell.db.delete_chat(chat.id):
                deleted += 1

        shell.current_chat = None
        shell.console.print_success(f"Deleted {deleted} chats.")
        return

    # Parse IDs and ranges
    ids = parse_ids(args)
    if not ids:
        shell.console.print_error("No valid IDs provided.")
        return

    deleted = []
    not_found = []

    for chat_id in ids:
        if shell.db.delete_chat(chat_id):
            deleted.append(chat_id)
            if shell.current_chat and shell.current_chat.id == chat_id:
                shell.current_chat = None
        else:
            not_found.append(chat_id)

    if deleted:
        shell.console.print_success(f"Deleted {len(deleted)} chat(s): {', '.join(map(str, deleted))}")
    if not_found:
        shell.console.print_warning(f"Not found: {', '.join(map(str, not_found))}")
