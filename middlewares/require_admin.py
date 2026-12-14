"""
Guards admin-only routes (e.g. ingestion) with a static API key.

Send it as:  X-API-Key: <ADMIN_API_KEY>
"""

import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from config import Settings, get_settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def require_admin(
    api_key: Annotated[str | None, Depends(api_key_header)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> None:
    if (
        not settings.ADMIN_API_KEY
        or not api_key
        or not secrets.compare_digest(api_key, settings.ADMIN_API_KEY)
    ):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
