"""Data models for Chask."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal


@dataclass
class Message:
    """A single chat message."""

    id: int | None
    chat_id: int
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Chat:
    """A chat session."""

    id: int | None
    title: str
    provider: str
    model: str
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    messages: list[Message] = field(default_factory=list)


@dataclass
class ProviderInfo:
    """Provider metadata."""

    name: str
    display_name: str
    models: list[str]
    default_model: str
    supports_streaming: bool = True
    description: str = ""
