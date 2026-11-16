from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import get_settings

_client: AsyncIOMotorClient | None = None


def get_client() -> AsyncIOMotorClient:
    """Return the process-wide Motor client, creating it on first use."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = AsyncIOMotorClient(settings.mongo_uri)
    return _client


async def get_database() -> AsyncGenerator[AsyncIOMotorDatabase, None]:
    """FastAPI dependency yielding the configured MongoDB database handle."""
    settings = get_settings()
    client = get_client()
    yield client[settings.mongo_db_name]


DatabaseDep = Annotated[AsyncIOMotorDatabase, Depends(get_database)]


async def ping_database(db: AsyncIOMotorDatabase) -> bool:
    """Ping MongoDB to confirm connectivity; returns True on success."""
    await db.command("ping")
    return True


async def close_client() -> None:
    """Close the Motor client on application shutdown."""
    global _client
    if _client is not None:
        _client.close()
        _client = None
