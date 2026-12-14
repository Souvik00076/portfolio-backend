"""
Application lifespan management.

Startup: open the Postgres pool and Redis connection, create the LLM strategy
chosen by LLM_PROVIDER; fail fast if any of them is unusable.
Shutdown: close everything gracefully.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from config import get_settings
from core.cache import RedisClient
from core.db import PostgresClient
from core.llm import GroqStrategy, LLMStrategy, OllamaStrategy

logger = logging.getLogger(__name__)


def create_llm() -> LLMStrategy:
    settings = get_settings()
    if not settings.LLM_MODEL:
        raise ValueError("LLM_MODEL is not set")
    if settings.LLM_PROVIDER == "groq":
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set")
        return GroqStrategy(api_key=settings.GROQ_API_KEY, model=settings.LLM_MODEL)
    return OllamaStrategy(model=settings.LLM_MODEL, base_url=settings.OLLAMA_BASE_URL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Portfolio AI Backend...")

    postgres = PostgresClient.get_instance()
    redis_client = RedisClient.get_instance()

    llm: LLMStrategy | None = None

    try:
        llm = create_llm()
        app.state.llm = llm
        logger.info("✓ LLM: %s (%s)", type(llm).__name__, llm.model)
        await postgres.connect()
        logger.info("✓ Postgres connected")
        await redis_client.connect()
        logger.info("✓ Redis connected")
    except Exception:
        logger.exception("✗ Startup failed")
        if llm is not None:
            await llm.close()
        await redis_client.close()
        await postgres.close()
        raise

    logger.info("✓ Startup complete")

    yield

    logger.info("Shutting down...")
    await app.state.llm.close()
    await redis_client.close()
    await postgres.close()
    logger.info("✓ Shutdown complete")
