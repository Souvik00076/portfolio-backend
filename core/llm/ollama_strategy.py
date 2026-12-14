"""
OllamaStrategy - Ollama through its OpenAI-compatible API (/v1), using the
OpenAI SDK. Ollama ignores the API key, but the SDK requires one.
"""

from collections.abc import AsyncIterator
from typing import Any

from openai import AsyncOpenAI

from .llm_strategy import ChatMessage, LLMStrategy


class OllamaStrategy(LLMStrategy):
    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434/v1",
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> None:
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = AsyncOpenAI(api_key="ollama", base_url=base_url)

    def _params(self, messages: list[ChatMessage]) -> dict[str, Any]:
        params: dict[str, Any] = {
            "model": self.model,
            "messages": [m.model_dump() for m in messages],
        }
        if self.temperature is not None:
            params["temperature"] = self.temperature
        if self.max_tokens is not None:
            params["max_tokens"] = self.max_tokens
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
