"""Entry point for Chask."""

import asyncio
import sys

from .cli import parse_args
from .config import config
from .database import Database
from .shell import Shell
from .ui import Console


def main() -> None:
    """Main entry point."""
    args = parse_args()
    console = Console()

    if args.list:
        db = Database(config.db_file)
        chats = db.list_chats(limit=20)
        total = db.count_chats()
        console.print_chat_list(chats, 1, total, 20)
        return

    if args.search:
        db = Database(config.db_file)
        results = db.search_chats(args.search)
        console.print_search_results(results)
        return

    shell = Shell(
        provider_name=args.provider,
        model=args.model,
        continue_chat_id=args.continue_id
    )

    try:
        asyncio.run(shell.run())
    except KeyboardInterrupt:
        console.print_info("\nGoodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
