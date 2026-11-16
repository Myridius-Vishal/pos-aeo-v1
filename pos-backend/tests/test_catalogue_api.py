from datetime import UTC, datetime
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient

from app.db import get_database
from app.main import app
from app.seed.items_seed_data import ITEMS_SEED_DATA


class _FakeCursor:
    def __init__(self, documents: list[dict[str, Any]]) -> None:
        self._documents = documents

    async def to_list(self, length: int | None = None) -> list[dict[str, Any]]:
        return self._documents


class _FakeItemsCollection:
    def __init__(self, documents: list[dict[str, Any]]) -> None:
        self._documents = documents

    def find(self, _filter: dict[str, Any], projection: dict[str, Any] | None = None) -> _FakeCursor:
        if projection is None:
            return _FakeCursor(self._documents)
        included_fields = [field for field, flag in projection.items() if flag == 1]
        projected = [{field: doc[field] for field in included_fields} for doc in self._documents]
        return _FakeCursor(projected)


class _FakeDatabase:
    def __init__(self, documents: list[dict[str, Any]]) -> None:
        self.items = _FakeItemsCollection(documents)

    def __getitem__(self, name: str) -> _FakeItemsCollection:
        assert name == "items"
        return self.items


def _seeded_documents() -> list[dict[str, Any]]:
    now = datetime.now(UTC)
    return [{**item, "_id": f"fake-{item['item_id']}", "created_at": now} for item in ITEMS_SEED_DATA]


@pytest.fixture(autouse=True)
def _override_database() -> None:
    fake_db = _FakeDatabase(_seeded_documents())

    async def _fake_get_database():
        yield fake_db

    app.dependency_overrides[get_database] = _fake_get_database
    yield
    app.dependency_overrides.pop(get_database, None)


@pytest.mark.asyncio
async def test_get_catalogue_returns_all_20_seeded_items() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/catalogue")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 20
    assert {"item_id", "name", "price", "default_quantity"} <= set(body[0].keys())
    assert "_id" not in body[0]
    assert "created_at" not in body[0]


@pytest.mark.asyncio
@pytest.mark.parametrize("method", ["post", "put", "patch", "delete"])
async def test_write_verbs_against_catalogue_return_405(method: str) -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.request(method.upper(), "/catalogue")

    assert response.status_code == 405
