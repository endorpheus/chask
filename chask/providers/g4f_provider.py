"""GPT4Free provider for Chask."""

from typing import AsyncIterator

from ..models import Message, ProviderInfo
from . import register_provider
from .base import BaseProvider


@register_provider("g4f")
class G4FProvider(BaseProvider):
    """GPT4Free provider using PollinationsAI."""

    # Free tier models via PollinationsAI
    MODELS = [
        "deepseek",
        "mistral",
        "llama",
        "qwen",
    ]

    @property
    def info(self) -> ProviderInfo:
        return ProviderInfo(
            name="g4f",
            display_name="GPT4Free (Pollinations)",
            models=self.MODELS,
            default_model="deepseek",
            supports_streaming=True,
            description="Free AI models via PollinationsAI - supports conversation history"
        )

    async def send_message(
        self,
        messages: list[Message],
        model: str | None = None
    ) -> AsyncIterator[str]:
        try:
            from g4f.client import AsyncClient
            from g4f.Provider import PollinationsAI
        except ImportError:
            yield "Error: g4f library not installed. Run: pip install g4f"
            return

        model_name = self.get_model(model)

        formatted_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        try:
            client = AsyncClient(provider=PollinationsAI)
            response = client.chat.completions.create(
                model=model_name,
                messages=formatted_messages,
                stream=True
            )

            async for chunk in response:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            yield f"\n\nError: {str(e)}"

    async def check_status(self) -> bool:
        try:
            from g4f.client import AsyncClient
            from g4f.Provider import PollinationsAI
            return True
        except ImportError:
            return False
