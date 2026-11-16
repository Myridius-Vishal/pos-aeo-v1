"""Integration test: master data is read-only after seeding (REQ-MD-003, BR-001)."""

import pytest
from httpx import AsyncClient
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.seed.seeder import ITEMS_COLLECTION

# The integration_app fixture is defined in tests/integration/conftest.py and is
# auto-discovered by pytest; no import is needed to use it by name below.


@pytest.mark.asyncio
async def test_get_catalogue_returns_all_20_seeded_items(
    integration_app: tuple[AsyncClient, AsyncIOMotorDatabase],
) -> None:
    client, _db = integration_app

    response = await client.get("/catalogue")

    assert response.status_code == 200
    assert len(response.json()) == 20


@pytest.mark.asyncio
@pytest.mark.parametrize("method", ["post", "put", "patch", "delete"])
async def test_write_verbs_against_catalogue_return_405_and_change_nothing(
    integration_app: tuple[AsyncClient, AsyncIOMotorDatabase],
    method: str,
) -> None:
    client, db = integration_app

    response = await client.request(method.upper(), "/catalogue")

    assert response.status_code == 405
    count_after: int = await db[ITEMS_COLLECTION].count_documents({})
    assert count_after == 20
