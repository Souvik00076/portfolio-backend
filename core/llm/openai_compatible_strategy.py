"""
OpenAICompatibleStrategy - LLMStrategy over any OpenAI-compatible
Chat Completions endpoint, using the official OpenAI SDK.

OpenAI, Groq and Ollama all speak this protocol; subclasses only set the
endpoint, credentials and provider quirks.
"""

import logging
from collections.abc import AsyncIterator
from typing import Any, ClassVar

from openai import AsyncOpenAI

from .llm_strategy import ChatMessage, LLMStrategy

logger = logging.getLogger(__name__)


class OpenAICompatibleStrategy(LLMStrategy):
    # Name of the output-token cap parameter the provider accepts.
    max_tokens_param: ClassVar[str] = "max_completion_tokens"

    def __init__(
        self,
        *,
        model: str,
        api_key: str,
        base_url: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        timeout: float = 60.0,
        max_retries: int = 2,
    ) -> None:
        if not model:
            raise ValueError(f"{type(self).__name__}: model is required")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )

    def _request_kwargs(self, messages: list[ChatMessage]) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": [m.model_dump() for m in messages],
        }
        # Only send optional params when set: some models reject them.
        if self.temperature is not None:
            kwargs["temperature"] = self.temperature
        if self.max_tokens is not None:
            kwargs[self.max_tokens_param] = self.max_tokens
        return kwargs

    async def generate(self, messages: list[ChatMessage]) -> str:
        response = await self._client.chat.completions.create(**self._request_kwargs(messages))
        return response.choices[0].message.content or ""

    async def stream(self, messages: list[ChatMessage]) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(
            **self._request_kwargs(messages), stream=True
        )
        async for chunk in stream:
            if chunk.choices and (delta := chunk.choices[0].delta.content):
                yield delta

    async def close(self) -> None:
        await self._client.close()
