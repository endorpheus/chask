"""Export command for Chask."""

import json
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from fpdf import FPDF

from . import register_command

if TYPE_CHECKING:
    from ..models import Chat
    from ..shell import Shell


@register_command("export", "Export current chat (md/json/txt/pdf)")
async def cmd_export(shell: "Shell", args: list[str]) -> None:
    """Export the current chat to a file."""
    if not shell.current_chat:
        shell.console.print_error("No active chat to export.")
        return

    format_type = args[0].lower() if args else "md"
    if format_type not in ("md", "json", "txt", "pdf"):
        shell.console.print_error("Format must be: md, json, txt, or pdf")
        return

    chat = shell.current_chat
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c if c.isalnum() or c in "-_ " else "_" for c in chat.title)
    filename = f"chask_{safe_title[:30]}_{timestamp}.{format_type}"
    export_dir = Path.cwd() / "exports"
    export_dir.mkdir(exist_ok=True)
    filepath = export_dir / filename

    if format_type == "pdf":
        _export_pdf(chat, filepath)
    elif format_type == "md":
        content = _export_markdown(chat)
        filepath.write_text(content, encoding="utf-8")
    elif format_type == "json":
        content = _export_json(chat)
        filepath.write_text(content, encoding="utf-8")
    else:
        content = _export_text(chat)
        filepath.write_text(content, encoding="utf-8")

    shell.console.print_success(f"Chat exported to: {filepath}")


def _export_markdown(chat) -> str:
    """Export chat as Markdown."""
    lines = [
        f"# {chat.title}",
        "",
        f"**Provider:** {chat.provider}/{chat.model}",
        f"**Created:** {chat.created_at.strftime('%Y-%m-%d %H:%M')}",
        "",
        "---",
        "",
    ]

    for msg in chat.messages:
        if msg.role == "user":
            lines.append(f"## User\n\n{msg.content}\n")
        elif msg.role == "assistant":
            lines.append(f"## Assistant\n\n{msg.content}\n")
        elif msg.role == "system":
            lines.append(f"## System\n\n{msg.content}\n")

    return "\n".join(lines)


def _export_json(chat) -> str:
    """Export chat as JSON."""
    data = {
        "id": chat.id,
        "title": chat.title,
        "provider": chat.provider,
        "model": chat.model,
        "created_at": chat.created_at.isoformat(),
        "updated_at": chat.updated_at.isoformat(),
        "messages": [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in chat.messages
        ]
    }
    return json.dumps(data, indent=2, ensure_ascii=False)


def _export_pdf(chat: "Chat", filepath: Path) -> None:
    """Export chat as PDF."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, chat.title, new_x="LMARGIN", new_y="NEXT")

    # Metadata
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, f"Provider: {chat.provider}/{chat.model}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Created: {chat.created_at.strftime('%Y-%m-%d %H:%M')}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)

    pdf.ln(4)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    # Messages
    for msg in chat.messages:
        role = msg.role.capitalize()
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, f"{role}:", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, msg.content)
        pdf.ln(3)

    pdf.output(str(filepath))


def _export_text(chat) -> str:
    """Export chat as plain text."""
    lines = [
        f"Chat: {chat.title}",
        f"Provider: {chat.provider}/{chat.model}",
        f"Created: {chat.created_at.strftime('%Y-%m-%d %H:%M')}",
        "",
        "=" * 40,
        "",
    ]

    for msg in chat.messages:
        role = msg.role.upper()
        lines.append(f"[{role}]")
        lines.append(msg.content)
        lines.append("")

    return "\n".join(lines)
