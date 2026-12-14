"""
RedisClient - Singleton async Redis connection manager.
"""

import logging

from redis.asyncio import ConnectionPool, Redis

from config import get_settings

logger = logging.getLogger(__name__)


class RedisClient:
    _instance: "RedisClient | None" = None

    def __init__(self) -> None:
        self._pool: ConnectionPool | None = None
        self._redis: Redis | None = None

    @classmethod
    def get_instance(cls) -> "RedisClient":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    async def connect(self) -> None:
        if self._redis is not None:
            return
        settings = get_settings()
        self._pool = ConnectionPool(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD or None,
            max_connections=settings.REDIS_MAX_CONNECTIONS,
            decode_responses=True,
            socket_timeout=5,
            socket_connect_timeout=5,
        )
        self._redis = Redis(connection_pool=self._pool)
        await self._redis.ping()

    def get_connection(self) -> Redis:
        if self._redis is None:
            raise ConnectionError("Redis client is not initialized")
        return self._redis

    async def ping(self) -> bool:
        try:
            return bool(await self.get_connection().ping())
        except Exception:
            logger.exception("Redis ping failed")
            return False

    async def close(self) -> None:
        if self._redis is not None:
            await self._redis.aclose()
            self._redis = None
        if self._pool is not None:
            await self._pool.disconnect()
            self._pool = None
            logger.info("Redis connection pool closed")
