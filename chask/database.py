"""SQLite database operations for Chask."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator

from .models import Chat, Message


class Database:
    """SQLite database manager."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        """Initialize database schema."""
        with self._connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS chats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    model TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
                    content TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_messages_chat_id ON messages(chat_id);
                CREATE INDEX IF NOT EXISTS idx_chats_updated_at ON chats(updated_at DESC);

                CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(
                    content,
                    message_id UNINDEXED,
                    tokenize='porter'
                );

                CREATE TRIGGER IF NOT EXISTS messages_ai AFTER INSERT ON messages BEGIN
                    INSERT INTO messages_fts(content, message_id) VALUES (new.content, new.id);
                END;

                CREATE TRIGGER IF NOT EXISTS messages_ad AFTER DELETE ON messages BEGIN
                    DELETE FROM messages_fts WHERE message_id = old.id;
                END;

                CREATE TRIGGER IF NOT EXISTS messages_au AFTER UPDATE ON messages BEGIN
                    UPDATE messages_fts SET content = new.content WHERE message_id = old.id;
                END;
            """)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        """Get a database connection."""
        conn = sqlite3.connect(
            self.db_path,
            detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def create_chat(self, title: str, provider: str, model: str) -> Chat:
        """Create a new chat session."""
        now = datetime.now()
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO chats (title, provider, model, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (title, provider, model, now, now)
            )
            chat_id = cursor.lastrowid
        return Chat(
            id=chat_id,
            title=title,
            provider=provider,
            model=model,
            created_at=now,
            updated_at=now
        )

    def get_chat(self, chat_id: int) -> Chat | None:
        """Get a chat by ID with all messages."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM chats WHERE id = ?", (chat_id,)
            ).fetchone()
            if not row:
                return None

            messages_rows = conn.execute(
                "SELECT * FROM messages WHERE chat_id = ? ORDER BY timestamp",
                (chat_id,)
            ).fetchall()

            messages = [
                Message(
                    id=m["id"],
                    chat_id=m["chat_id"],
                    role=m["role"],
                    content=m["content"],
                    timestamp=m["timestamp"] if isinstance(m["timestamp"], datetime)
                    else datetime.fromisoformat(m["timestamp"])
                )
                for m in messages_rows
            ]

            return Chat(
                id=row["id"],
                title=row["title"],
                provider=row["provider"],
                model=row["model"],
                created_at=row["created_at"] if isinstance(row["created_at"], datetime)
                else datetime.fromisoformat(row["created_at"]),
                updated_at=row["updated_at"] if isinstance(row["updated_at"], datetime)
                else datetime.fromisoformat(row["updated_at"]),
                messages=messages
            )

    def list_chats(self, limit: int = 20, offset: int = 0) -> list[Chat]:
        """List chats with pagination."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM chats ORDER BY updated_at DESC LIMIT ? OFFSET ?",
                (limit, offset)
            ).fetchall()

            return [
                Chat(
                    id=row["id"],
                    title=row["title"],
                    provider=row["provider"],
                    model=row["model"],
                    created_at=row["created_at"] if isinstance(row["created_at"], datetime)
                    else datetime.fromisoformat(row["created_at"]),
                    updated_at=row["updated_at"] if isinstance(row["updated_at"], datetime)
                    else datetime.fromisoformat(row["updated_at"])
                )
                for row in rows
            ]

    def count_chats(self) -> int:
        """Count total number of chats."""
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) as count FROM chats").fetchone()
            return row["count"]

    def search_chats(self, query: str, limit: int = 20) -> list[tuple[Chat, str]]:
        """Search chats by content using FTS5."""
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT DISTINCT c.*, m.content as snippet
                FROM messages_fts f
                JOIN messages m ON m.id = f.message_id
                JOIN chats c ON c.id = m.chat_id
                WHERE messages_fts MATCH ?
                ORDER BY c.updated_at DESC
                LIMIT ?
            """, (query, limit)).fetchall()

            return [
                (
                    Chat(
                        id=row["id"],
                        title=row["title"],
                        provider=row["provider"],
                        model=row["model"],
                        created_at=row["created_at"] if isinstance(row["created_at"], datetime)
                        else datetime.fromisoformat(row["created_at"]),
                        updated_at=row["updated_at"] if isinstance(row["updated_at"], datetime)
                        else datetime.fromisoformat(row["updated_at"])
                    ),
                    row["snippet"][:100] + "..." if len(row["snippet"]) > 100 else row["snippet"]
                )
                for row in rows
            ]

    def rename_chat(self, chat_id: int, new_title: str) -> bool:
        """Rename a chat."""
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE chats SET title = ?, updated_at = ? WHERE id = ?",
                (new_title, datetime.now(), chat_id)
            )
            return cursor.rowcount > 0

    def delete_chat(self, chat_id: int) -> bool:
        """Delete a chat and all its messages."""
        with self._connect() as conn:
            conn.execute("DELETE FROM messages WHERE chat_id = ?", (chat_id,))
            cursor = conn.execute("DELETE FROM chats WHERE id = ?", (chat_id,))
            return cursor.rowcount > 0

    def add_message(self, chat_id: int, role: str, content: str) -> Message:
        """Add a message to a chat."""
        now = datetime.now()
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO messages (chat_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
                (chat_id, role, content, now)
            )
            conn.execute(
                "UPDATE chats SET updated_at = ? WHERE id = ?",
                (now, chat_id)
            )
            return Message(
                id=cursor.lastrowid,
                chat_id=chat_id,
                role=role,
                content=content,
                timestamp=now
            )

    def fork_chat(self, chat_id: int, provider: str, model: str) -> Chat | None:
        """Fork a chat by creating a copy with all its messages."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM chats WHERE id = ?", (chat_id,)
            ).fetchone()
            if not row:
                return None

            now = datetime.now()
            original_title = row["title"]
            new_title = f"Fork of {original_title}"

            cursor = conn.execute(
                "INSERT INTO chats (title, provider, model, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (new_title, provider, model, now, now)
            )
            new_chat_id = cursor.lastrowid

            messages_rows = conn.execute(
                "SELECT role, content, timestamp FROM messages WHERE chat_id = ? ORDER BY timestamp",
                (chat_id,)
            ).fetchall()

            messages = []
            for m in messages_rows:
                msg_cursor = conn.execute(
                    "INSERT INTO messages (chat_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
                    (new_chat_id, m["role"], m["content"], m["timestamp"])
                )
                messages.append(Message(
                    id=msg_cursor.lastrowid,
                    chat_id=new_chat_id,
                    role=m["role"],
                    content=m["content"],
                    timestamp=m["timestamp"] if isinstance(m["timestamp"], datetime)
                    else datetime.fromisoformat(m["timestamp"])
                ))

            return Chat(
                id=new_chat_id,
                title=new_title,
                provider=provider,
                model=model,
                created_at=now,
                updated_at=now,
                messages=messages
            )

    def get_messages(self, chat_id: int) -> list[Message]:
        """Get all messages for a chat."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM messages WHERE chat_id = ? ORDER BY timestamp",
                (chat_id,)
            ).fetchall()

            return [
                Message(
                    id=row["id"],
                    chat_id=row["chat_id"],
                    role=row["role"],
                    content=row["content"],
                    timestamp=row["timestamp"] if isinstance(row["timestamp"], datetime)
                    else datetime.fromisoformat(row["timestamp"])
                )
                for row in rows
            ]
