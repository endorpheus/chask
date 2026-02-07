"""Command-line argument parsing for Chask."""

import argparse

from . import __version__


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="chask",
        description="Terminal AI chat client for free AI services",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  chask                     Start interactive shell
  chask --list              List recent chats
  chask -c 5                Continue chat #5
  chask -p g4f -m gpt-4     Use specific provider and model
        """
    )

    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )

    parser.add_argument(
        "-p", "--provider",
        metavar="NAME",
        help="AI provider to use (g4f, duckduckgo)"
    )

    parser.add_argument(
        "-m", "--model",
        metavar="NAME",
        help="Model to use"
    )

    parser.add_argument(
        "-c", "--continue",
        dest="continue_id",
        type=int,
        metavar="ID",
        help="Continue an existing chat by ID"
    )

    parser.add_argument(
        "-l", "--list",
        action="store_true",
        help="List recent chats and exit"
    )

    parser.add_argument(
        "-s", "--search",
        metavar="QUERY",
        help="Search chats and exit"
    )

    return parser.parse_args()
