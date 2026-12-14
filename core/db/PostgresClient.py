"""
PostgresClient - Singleton asyncpg connection pool with pgvector registered.
"""

import logging
from typing import Optional

import asyncpg
from pgvector.asyncpg import register_vector

from config import get_settings

logger = logging.getLogger(__name__)


class PostgresClient:
    _instance: Optional["PostgresClient"] = None

    def __init__(self) -> None:
        self._pool: Optional[asyncpg.Pool] = None

    @classmethod
    def get_instance(cls) -> "PostgresClient":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    async def connect(self) -> None:
        if self._pool is not None:
            return
        settings = get_settings()
        self._pool = await asyncpg.create_pool(
            dsn=settings.postgres_dsn,
            min_size=settings.POSTGRES_POOL_MIN,
            max_size=settings.POSTGRES_POOL_MAX,
            init=register_vector,
            command_timeout=30,
        )

    def get_pool(self) -> asyncpg.Pool:
        if self._pool is None:
            raise ConnectionError("Postgres pool is not initialized")
        return self._pool

    async def ping(self) -> bool:
        try:
            async with self.get_pool().acquire() as conn:
                return await conn.fetchval("SELECT 1") == 1
        except Exception as e:
            logger.error(f"Postgres ping failed: {e}")
            return False

    async def close(self) -> None:
        if self._pool is not None:
            await self._pool.close()
            self._pool = None
            logger.info("Postgres pool closed")
