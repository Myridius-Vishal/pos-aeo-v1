"""Integration test: idempotent master-data seeding across repeated app startups (REQ-MD-001, BR-002, WF-001)."""

import os
import uuid

import pytest

import app.db as db_module
from app.config import get_settings
from app.db import get_client
from app.main import app
from app.seed.seeder import ITEMS_COLLECTION


@pytest.mark.asyncio
async def test_seeding_is_idempotent_across_repeated_startups() -> None:
    test_db_name = f"pos_integration_test_{uuid.uuid4().hex[:8]}"
    os.environ["POS_MONGO_DB_NAME"] = test_db_name
    get_settings.cache_clear()
    db_module._client = None  # fresh client bound to this test's event loop

    try:
        # First startup against an empty database: should insert exactly 20 Items.
        async with app.router.lifespan_context(app):
            db = get_client()[get_settings().mongo_db_name]
            count_after_first_start = await db[ITEMS_COLLECTION].count_documents({})
        assert count_after_first_start == 20

        # Second startup against the now-populated database: must be skipped, count unchanged.
        async with app.router.lifespan_context(app):
            db = get_client()[get_settings().mongo_db_name]
            count_after_second_start = await db[ITEMS_COLLECTION].count_documents({})
        assert count_after_second_start == 20
    finally:
        await get_client().drop_database(test_db_name)
        db_module._client = None
        del os.environ["POS_MONGO_DB_NAME"]
        get_settings.cache_clear()
