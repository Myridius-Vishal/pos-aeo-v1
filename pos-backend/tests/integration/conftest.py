"""Shared fixture for integration tests: boots the real FastAPI app (running
its actual lifespan, so startup seeding and index creation execute) against
an isolated, per-test MongoDB database, and tears that database down after.
"""

import os
import uuid
from collections.abc import AsyncIterator

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from motor.motor_asyncio import AsyncIOMotorDatabase

import app.db as db_module
from app.config import get_settings
from app.db import get_client
from app.main import app


@pytest_asyncio.fixture
async def integration_app() -> AsyncIterator[tuple[AsyncClient, AsyncIOMotorDatabase]]:
    """Yield (httpx AsyncClient, Motor database) wired to an isolated test database.

    Requires a reachable MongoDB instance at POS_MONGO_URI (default
    mongodb://localhost:27017), matching pos-backend's own configuration.

    The cached Motor client in app.db is bound to the event loop that created
    it; since each test function runs in its own event loop, that cached
    client is reset to None here (not closed, since its loop may already be
    gone) so get_client() creates a fresh one bound to this test's loop.
    """
    test_db_name = f"pos_integration_test_{uuid.uuid4().hex[:8]}"
    os.environ["POS_MONGO_DB_NAME"] = test_db_name
    get_settings.cache_clear()
    db_module._client = None

    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            db = get_client()[get_settings().mongo_db_name]
            yield client, db

    await get_client().drop_database(test_db_name)
    db_module._client = None
    del os.environ["POS_MONGO_DB_NAME"]
    get_settings.cache_clear()
