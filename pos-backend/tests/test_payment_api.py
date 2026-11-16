from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient

from app.db import get_database
from app.domain.billing import BILL_COUNTERS_COLLECTION, BILLS_COLLECTION
from app.domain.cart import Cart
from app.main import app
from app.routers import cart as cart_router_module

_ITEMS_BY_ID: dict[str, dict[str, Any]] = {
    "ITEM-007": {"item_id": "ITEM-007", "name": "Notebook - 200 pages", "price": 45.0, "default_quantity": 1},
}


class _FakeItemsCollection:
    async def find_one(self, query: dict[str, Any]) -> dict[str, Any] | None:
        return _ITEMS_BY_ID.get(query.get("item_id"))


class _FakeCounterCollection:
    def __init__(self) -> None:
        self._docs: dict[str, dict[str, Any]] = {}

    async def find_one_and_update(
        self,
        filter_: dict[str, Any],
        update: dict[str, Any],
        upsert: bool = False,
        return_document: Any = None,
    ) -> dict[str, Any]:
        doc_id = filter_["_id"]
        doc = self._docs.get(doc_id, {"_id": doc_id, "sequence_value": 0})
        doc = {**doc, "sequence_value": doc["sequence_value"] + update["$inc"]["sequence_value"]}
        self._docs[doc_id] = doc
        return doc


class _FakeBillsCollection:
    def __init__(self) -> None:
        self.inserted: list[dict[str, Any]] = []

    async def insert_one(self, document: dict[str, Any]) -> None:
        self.inserted.append(document)


class _FakeDatabase:
    def __init__(self) -> None:
        self._collections: dict[str, Any] = {
            "items": _FakeItemsCollection(),
            BILL_COUNTERS_COLLECTION: _FakeCounterCollection(),
            BILLS_COLLECTION: _FakeBillsCollection(),
        }

    def __getitem__(self, name: str) -> Any:
        return self._collections[name]


@pytest.fixture
def fake_db() -> _FakeDatabase:
    db = _FakeDatabase()
    cart_router_module._cart = Cart()

    async def _fake_get_database():
        yield db

    app.dependency_overrides[get_database] = _fake_get_database
    yield db
    app.dependency_overrides.pop(get_database, None)
    cart_router_module._cart = Cart()


@pytest.mark.asyncio
async def test_pay_empty_cart_returns_400_and_creates_no_bill(fake_db: _FakeDatabase) -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/payment")

    assert response.status_code == 400
    assert response.json()["detail"]["error_code"] == "EMPTY_CART"
    assert fake_db[BILLS_COLLECTION].inserted == []


@pytest.mark.asyncio
async def test_pay_non_empty_cart_returns_201_and_clears_cart(fake_db: _FakeDatabase) -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/cart/items", json={"item_id": "ITEM-007"})
        pay_response = await client.post("/payment")
        cart_response = await client.get("/cart")

    assert pay_response.status_code == 201
    body = pay_response.json()
    assert body["bill_number"] == 1
    assert body["payment_status"] == "Paid"
    assert body["grand_total"] == pytest.approx(45.0)
    assert len(fake_db[BILLS_COLLECTION].inserted) == 1

    assert cart_response.json() == {"line_items": [], "grand_total": 0}


@pytest.mark.asyncio
async def test_repeated_pay_after_success_returns_400_with_no_duplicate_bill(fake_db: _FakeDatabase) -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/cart/items", json={"item_id": "ITEM-007"})
        first_response = await client.post("/payment")
        second_response = await client.post("/payment")

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()["detail"]["error_code"] == "EMPTY_CART"
    assert len(fake_db[BILLS_COLLECTION].inserted) == 1
