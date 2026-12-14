"""
GroqStrategy - Groq through its OpenAI-compatible API, using the OpenAI SDK.
"""

from collections.abc import AsyncIterator
from typing import Any

from openai import AsyncOpenAI

from .llm_strategy import ChatMessage, LLMStrategy


class GroqStrategy(LLMStrategy):
    BASE_URL = "https://api.groq.com/openai/v1"

    def __init__(
        self,
        api_key: str,
        model: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> None:
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = AsyncOpenAI(api_key=api_key, base_url=self.BASE_URL)

    def _params(self, messages: list[ChatMessage]) -> dict[str, Any]:
        params: dict[str, Any] = {
            "model": self.model,
            "messages": [m.model_dump() for m in messages],
        }
        if self.temperature is not None:
            params["temperature"] = self.temperature
        if self.max_tokens is not None:
            params["max_completion_tokens"] = self.max_tokens
        return params

    async def generate(self, messages: list[ChatMessage]) -> str:
        response = await self._client.chat.completions.create(**self._params(messages))
        return response.choices[0].message.content or ""

    async def stream(self, messages: list[ChatMessage]) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(**self._params(messages), stream=True)
        async for chunk in stream:
            if chunk.choices and (delta := chunk.choices[0].delta.content):
                yield delta

    async def close(self) -> None:
        await self._client.close()
