from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, status

from app.config import get_settings
from app.db import DatabaseDep, close_client, ping_database


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan: nothing to warm up yet beyond lazy Motor init."""
    yield
    await close_client()


settings = get_settings()
app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)


@app.get("/health", tags=["health"])
async def health_check(db: DatabaseDep) -> dict[str, str]:
    """Report service health, including MongoDB connectivity."""
    try:
        await ping_database(db)
    except Exception as exc:  # noqa: BLE001 - surfaced as a 503 for the caller
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database unavailable: {exc}",
        ) from exc
    return {"status": "ok", "database": "reachable"}
