"""
OpenAIStrategy - OpenAI's hosted API.
"""

from .openai_compatible_strategy import OpenAICompatibleStrategy


class OpenAIStrategy(OpenAICompatibleStrategy):
    DEFAULT_BASE_URL = "https://api.openai.com/v1"

    def __init__(self, *, api_key: str, base_url: str | None = None, **kwargs) -> None:
        if not api_key:
            raise ValueError("OpenAIStrategy: OPENAI_API_KEY is required")
        super().__init__(api_key=api_key, base_url=base_url or self.DEFAULT_BASE_URL, **kwargs)
