"""Integration test: repeated Pay clicks never create duplicate Bills (REQ-PAY-002, REQ-PAY-003, BR-004, BR-006)."""

import pytest
from httpx import AsyncClient
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.domain.billing import BILLS_COLLECTION
from app.domain.cart import Cart
from app.routers import cart as cart_router_module

# The integration_app fixture is defined in tests/integration/conftest.py and is
# auto-discovered by pytest; no import is needed to use it by name below.


@pytest.mark.asyncio
async def test_two_consecutive_payments_on_same_cart_create_exactly_one_bill(
    integration_app: tuple[AsyncClient, AsyncIOMotorDatabase],
) -> None:
    client, db = integration_app
    cart_router_module._cart = Cart()  # isolate from any other test's cart state

    catalogue = (await client.get("/catalogue")).json()
    item_id = catalogue[0]["item_id"]
    await client.post("/cart/items", json={"item_id": item_id})

    first_response = await client.post("/payment")
    second_response = await client.post("/payment")

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()["detail"]["error_code"] == "EMPTY_CART"

    bill_count = await db[BILLS_COLLECTION].count_documents({})
    assert bill_count == 1
