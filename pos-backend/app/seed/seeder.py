"""Idempotent startup seeding of the Item master-data catalogue.

On every application start, checks whether the items collection already has
documents; if empty, bulk-inserts the fixed 20-item seed set. If documents
already exist, seeding is skipped entirely (REQ-MD-001, BR-002).
"""

from datetime import UTC, datetime
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.seed.items_seed_data import ITEMS_SEED_DATA

# Centralized collection name so the catalogue router (added in a later task)
# reads from the exact same collection this seeder writes to.
ITEMS_COLLECTION = "items"


async def seed_items_if_empty(db: AsyncIOMotorDatabase) -> int:
    """Seed the items collection with the fixed catalogue if it is empty.

    Returns the number of documents inserted (0 if seeding was skipped
    because the collection already contained documents).
    """
    collection = db[ITEMS_COLLECTION]
    existing_count = await collection.count_documents({}, limit=1)
    if existing_count > 0:
        return 0

    now = datetime.now(UTC)
    documents: list[dict[str, Any]] = [
        {**item, "created_at": now} for item in ITEMS_SEED_DATA
    ]
    result = await collection.insert_many(documents)
    return len(result.inserted_ids)
