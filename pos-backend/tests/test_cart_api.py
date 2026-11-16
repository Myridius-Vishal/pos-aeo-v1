from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient

from app import routers
from app.db import get_database
from app.domain.cart import Cart
from app.main import app
from app.routers import cart as cart_router_module

_ITEMS_BY_ID: dict[str, dict[str, Any]] = {
    "ITEM-007": {"item_id": "ITEM-007", "name": "Notebook - 200 pages", "price": 45.0, "default_quantity": 1},
    "ITEM-010": {"item_id": "ITEM-010", "name": "Sticky Notes - Pack of 3", "price": 35.0, "default_quantity": 3},
}


class _FakeItemsCollection:
    async def find_one(self, query: dict[str, Any]) -> dict[str, Any] | None:
        return _ITEMS_BY_ID.get(query.get("item_id"))


class _FakeDatabase:
    def __init__(self) -> None:
        self.items = _FakeItemsCollection()

    def __getitem__(self, name: str) -> _FakeItemsCollection:
        assert name == "items"
        return self.items


@pytest.fixture(autouse=True)
def _reset_cart_and_override_database() -> None:
    cart_router_module._cart = Cart()

    async def _fake_get_database():
        yield _FakeDatabase()

    app.dependency_overrides[get_database] = _fake_get_database
    yield
    app.dependency_overrides.pop(get_database, None)
    cart_router_module._cart = Cart()


@pytest.mark.asyncio
async def test_add_cart_item_with_valid_item_id_returns_200_with_updated_cart() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/cart/items", json={"item_id": "ITEM-010"})

    assert response.status_code == 200
    body = response.json()
    assert body["line_items"][0]["item_id"] == "ITEM-010"
    assert body["line_items"][0]["quantity"] == 3
    assert body["grand_total"] == pytest.approx(105.0)


@pytest.mark.asyncio
async def test_add_cart_item_with_unknown_item_id_returns_404() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/cart/items", json={"item_id": "ITEM-999"})

    assert response.status_code == 404
    assert response.json()["detail"]["error_code"] == "ITEM_NOT_FOUND"


@pytest.mark.asyncio
async def test_update_quantity_for_item_not_in_cart_returns_404() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.patch("/cart/items/ITEM-007", json={"quantity": 2})

    assert response.status_code == 404
    assert response.json()["detail"]["error_code"] == "CART_ITEM_NOT_FOUND"


@pytest.mark.asyncio
async def test_update_quantity_for_existing_item_updates_cart() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/cart/items", json={"item_id": "ITEM-007"})
        response = await client.patch("/cart/items/ITEM-007", json={"quantity": 5})

    assert response.status_code == 200
    assert response.json()["line_items"][0]["quantity"] == 5


@pytest.mark.asyncio
async def test_remove_cart_item_deletes_line_item_and_returns_updated_cart() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/cart/items", json={"item_id": "ITEM-007"})
        response = await client.delete("/cart/items/ITEM-007")

    assert response.status_code == 200
    assert response.json()["line_items"] == []
    assert response.json()["grand_total"] == 0


@pytest.mark.asyncio
async def test_remove_cart_item_not_in_cart_returns_404() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.delete("/cart/items/ITEM-007")

    assert response.status_code == 404
    assert response.json()["detail"]["error_code"] == "CART_ITEM_NOT_FOUND"


@pytest.mark.asyncio
async def test_get_cart_returns_current_line_items_and_grand_total() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/cart/items", json={"item_id": "ITEM-007"})
        response = await client.get("/cart")

    assert response.status_code == 200
    body = response.json()
    assert len(body["line_items"]) == 1
    assert body["grand_total"] == pytest.approx(45.0)
