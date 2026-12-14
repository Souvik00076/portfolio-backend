from fastapi import APIRouter, Response, status
from pydantic import BaseModel

from core.cache import RedisClient
from core.db import PostgresClient

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    status: str


class ReadinessResponse(BaseModel):
    status: str
    postgres: bool
    redis: bool


@router.get("/health", response_model=HealthResponse)
async def health():
    """Liveness: the process is up."""
    return HealthResponse(status="healthy")


@router.get("/ready", response_model=ReadinessResponse)
async def ready(response: Response):
    """Readiness: dependencies are reachable."""
    pg_ok = await PostgresClient.get_instance().ping()
    redis_ok = await RedisClient.get_instance().ping()
    ok = pg_ok and redis_ok
    if not ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return ReadinessResponse(status="ready" if ok else "degraded", postgres=pg_ok, redis=redis_ok)
