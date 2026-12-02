import re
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

    def find(self, filter_: dict[str, Any], projection: dict[str, Any] | None = None) -> _FakeCursor:
        documents = self._documents
        name_filter = (filter_ or {}).get("name")
        if name_filter is not None:
            pattern = re.compile(name_filter["$regex"], re.IGNORECASE if name_filter.get("$options") == "i" else 0)
            documents = [doc for doc in documents if pattern.search(doc["name"])]

        if projection is None:
            return _FakeCursor(documents)
        included_fields = [field for field, flag in projection.items() if flag == 1]
        projected = [{field: doc[field] for field in included_fields} for doc in documents]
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


def _matching_term() -> str:
    """A lowercase substring guaranteed to match exactly one seeded item name,
    used to assert case-insensitive substring search without hardcoding a
    specific catalogue item.
    """
    sample_name = ITEMS_SEED_DATA[0]["name"]
    return sample_name[: max(3, len(sample_name) // 2)].lower()


@pytest.mark.asyncio
async def test_catalogue_search_matches_case_insensitive_substring_anywhere_in_name() -> None:
    term = _matching_term()
    expected_matches = {
        item["item_id"] for item in ITEMS_SEED_DATA if term in item["name"].lower()
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/catalogue", params={"q": term.upper()})

    assert response.status_code == 200
    body = response.json()
    assert {item["item_id"] for item in body} == expected_matches
    assert len(body) > 0


@pytest.mark.asyncio
@pytest.mark.parametrize("q_value", [None, "", "   "])
async def test_catalogue_search_blank_q_returns_full_unfiltered_catalogue(q_value: str | None) -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        params = {"q": q_value} if q_value is not None else {}
        response = await client.get("/catalogue", params=params)

    assert response.status_code == 200
    assert len(response.json()) == 20


@pytest.mark.asyncio
async def test_catalogue_search_with_no_match_returns_empty_array() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/catalogue", params={"q": "zzzzzz-no-such-item-zzzzzz"})

    assert response.status_code == 200
    assert response.json() == []
