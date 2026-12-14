"""
Application lifespan management.

Startup: open the Postgres pool and Redis connection, fail fast if either is down.
Shutdown: close both gracefully.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.cache import RedisClient
from core.db import PostgresClient
from core.llm import close_llm

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Portfolio AI Backend...")

    postgres = PostgresClient.get_instance()
    redis_client = RedisClient.get_instance()

    try:
        await postgres.connect()
        logger.info("✓ Postgres connected")
        await redis_client.connect()
        logger.info("✓ Redis connected")
    except Exception:
        logger.exception("✗ Startup failed")
        await redis_client.close()
        await postgres.close()
        raise

    logger.info("✓ Startup complete")

    yield

    logger.info("Shutting down...")
    await close_llm()
    await redis_client.close()
    await postgres.close()
    logger.info("✓ Shutdown complete")
