"""Base provider interface for Chask."""

from abc import ABC, abstractmethod
from typing import AsyncIterator

from ..models import Message, ProviderInfo


class BaseProvider(ABC):
    """Abstract base class for AI providers."""

    @property
    @abstractmethod
    def info(self) -> ProviderInfo:
        """Get provider metadata."""
        ...

    @abstractmethod
    async def send_message(
        self,
        messages: list[Message],
        model: str | None = None
    ) -> AsyncIterator[str]:
        """Send messages and yield response chunks.

        Args:
            messages: List of messages in the conversation.
            model: Optional model override.

        Yields:
            Response text chunks as they arrive.
        """
        ...

    async def check_status(self) -> bool:
        """Check if the provider is available.

        Returns:
            True if provider is available, False otherwise.
        """
        return True

    def get_model(self, model: str | None = None) -> str:
        """Get the model to use, falling back to default."""
        if model and model in self.info.models:
            return model
        return self.info.default_model
