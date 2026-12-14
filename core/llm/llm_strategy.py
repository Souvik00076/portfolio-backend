"""
LLMStrategy - abstract chat-completion provider.

Concrete providers live next to this file; pick one with core.llm.get_llm().
"""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import Literal

from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class LLMStrategy(ABC):
    @abstractmethod
    async def generate(self, messages: list[ChatMessage]) -> str:
        """Return the full completion."""

    @abstractmethod
    def stream(self, messages: list[ChatMessage]) -> AsyncIterator[str]:
        """Yield the completion as text chunks."""

    @abstractmethod
    async def close(self) -> None:
        """Release network resources."""
