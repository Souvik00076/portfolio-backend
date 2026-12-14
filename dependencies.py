from typing import Annotated

import asyncpg
from fastapi import Depends, Request
from redis.asyncio import Redis

from config import Settings, get_settings
from core.cache import RedisClient
from core.db import PostgresClient
from core.llm import LLMStrategy
from middlewares.require_admin import require_admin


async def get_db_pool() -> asyncpg.Pool:
    return PostgresClient.get_instance().get_pool()


async def get_redis() -> Redis:
    return RedisClient.get_instance().get_connection()


async def get_llm(request: Request) -> LLMStrategy:
    return request.app.state.llm


SettingsDep = Annotated[Settings, Depends(get_settings)]
DBPoolDep = Annotated[asyncpg.Pool, Depends(get_db_pool)]
RedisDep = Annotated[Redis, Depends(get_redis)]
AdminDep = Annotated[None, Depends(require_admin)]
LLMDep = Annotated[LLMStrategy, Depends(get_llm)]
