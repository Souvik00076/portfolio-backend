"""
OllamaStrategy - Ollama through its OpenAI-compatible API (/v1).
Ollama ignores the API key, but the SDK requires one.
"""

from .llm_strategy import LLMStrategy


class OllamaStrategy(LLMStrategy):
    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434/v1",
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> None:
        super().__init__(
            api_key="ollama",
            base_url=base_url,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    @property
    def max_tokens_param(self) -> str:
        return "max_tokens"
