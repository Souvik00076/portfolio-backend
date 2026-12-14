"""
GroqStrategy - Groq through its OpenAI-compatible API.
"""

from .llm_strategy import LLMStrategy


class GroqStrategy(LLMStrategy):
    BASE_URL = "https://api.groq.com/openai/v1"

    def __init__(
        self,
        api_key: str,
        model: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=self.BASE_URL,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    @property
    def max_tokens_param(self) -> str:
        return "max_completion_tokens"
