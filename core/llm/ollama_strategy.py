"""
OllamaStrategy - a local/self-hosted Ollama server via its OpenAI-compatible
endpoint (/v1). Ollama ignores the API key, but the SDK requires one.
"""

from .openai_compatible_strategy import OpenAICompatibleStrategy


class OllamaStrategy(OpenAICompatibleStrategy):
    DEFAULT_BASE_URL = "http://localhost:11434/v1"
    max_tokens_param = "max_tokens"

    def __init__(self, *, base_url: str | None = None, api_key: str = "ollama", **kwargs) -> None:
        super().__init__(
            api_key=api_key or "ollama",
            base_url=base_url or self.DEFAULT_BASE_URL,
            **kwargs,
        )
