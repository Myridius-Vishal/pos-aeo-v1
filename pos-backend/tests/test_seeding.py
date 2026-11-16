from typing import Any

import pytest

from app.seed.items_seed_data import ITEMS_SEED_DATA
from app.seed.seeder import seed_items_if_empty


class _FakeInsertManyResult:
    def __init__(self, inserted_ids: list[int]) -> None:
        self.inserted_ids = inserted_ids


class _FakeCollection:
    """Minimal async fake standing in for a Motor collection."""

    def __init__(self, initial_count: int = 0) -> None:
        self._count = initial_count
        self.inserted_documents: list[dict[str, Any]] = []

    async def count_documents(self, _filter: dict[str, Any], limit: int | None = None) -> int:
        return self._count

    async def insert_many(self, documents: list[dict[str, Any]]) -> _FakeInsertManyResult:
        self.inserted_documents.extend(documents)
        self._count += len(documents)
        return _FakeInsertManyResult(inserted_ids=list(range(len(documents))))


class _FakeDatabase:
    def __init__(self, initial_count: int = 0) -> None:
        self.items = _FakeCollection(initial_count=initial_count)

    def __getitem__(self, name: str) -> _FakeCollection:
        assert name == "items"
        return self.items


@pytest.mark.asyncio
async def test_seeds_exactly_20_items_when_collection_empty() -> None:
    db = _FakeDatabase(initial_count=0)

    inserted_count = await seed_items_if_empty(db)  # type: ignore[arg-type]

    assert inserted_count == 20
    assert len(db.items.inserted_documents) == 20
    item_ids = {doc["item_id"] for doc in db.items.inserted_documents}
    assert len(item_ids) == 20


@pytest.mark.asyncio
async def test_at_least_one_seeded_item_has_default_quantity_greater_than_one() -> None:
    assert any(item["default_quantity"] > 1 for item in ITEMS_SEED_DATA)


@pytest.mark.asyncio
async def test_seeding_skipped_when_collection_already_populated() -> None:
    db = _FakeDatabase(initial_count=20)

    inserted_count = await seed_items_if_empty(db)  # type: ignore[arg-type]

    assert inserted_count == 0
    assert db.items.inserted_documents == []
    assert db.items._count == 20
