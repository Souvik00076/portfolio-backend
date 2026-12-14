"""
Builds the configured LLMStrategy from settings (LLM_PROVIDER).

get_llm() returns one shared instance so the HTTP connection pool is reused;
close_llm() is called on shutdown.
"""

from functools import lru_cache

from config import get_settings

from .groq_strategy import GroqStrategy
from .llm_strategy import LLMStrategy
from .ollama_strategy import OllamaStrategy
from .openai_strategy import OpenAIStrategy


def build_llm(provider: str | None = None) -> LLMStrategy:
    settings = get_settings()
    provider = (provider or settings.LLM_PROVIDER).strip().lower()
    common = {
        "model": settings.LLM_MODEL,
        "temperature": settings.LLM_TEMPERATURE,
        "max_tokens": settings.LLM_MAX_TOKENS,
        "timeout": settings.LLM_TIMEOUT,
        "max_retries": settings.LLM_MAX_RETRIES,
    }

    match provider:
        case "openai":
            return OpenAIStrategy(
                api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL, **common
            )
        case "groq":
            return GroqStrategy(
                api_key=settings.GROQ_API_KEY, base_url=settings.GROQ_BASE_URL, **common
            )
        case "ollama":
            return OllamaStrategy(base_url=settings.OLLAMA_BASE_URL, **common)
        case _:
            raise ValueError(
                f"Unknown LLM_PROVIDER '{provider}'. Expected one of: openai, groq, ollama"
            )


@lru_cache
def get_llm() -> LLMStrategy:
    return build_llm()


async def close_llm() -> None:
    if get_llm.cache_info().currsize:
        await get_llm().close()
        get_llm.cache_clear()
