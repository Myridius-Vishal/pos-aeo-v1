"""Integration test: DB-direct verification that a paid Bill is persisted correctly (REQ-BILL-001, REQ-BILL-004)."""

import pytest
from httpx import AsyncClient
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.domain.billing import BILLS_COLLECTION
from app.domain.cart import Cart
from app.routers import cart as cart_router_module

# The integration_app fixture is defined in tests/integration/conftest.py and is
# auto-discovered by pytest; no import is needed to use it by name below.


@pytest.mark.asyncio
async def test_paid_bill_is_persisted_with_correct_bill_number_and_payment_status(
    integration_app: tuple[AsyncClient, AsyncIOMotorDatabase],
) -> None:
    client, db = integration_app
    cart_router_module._cart = Cart()  # isolate from any other test's cart state

    catalogue = (await client.get("/catalogue")).json()
    item_id = catalogue[0]["item_id"]
    await client.post("/cart/items", json={"item_id": item_id})

    pay_response = await client.post("/payment")
    assert pay_response.status_code == 201
    bill_number = pay_response.json()["bill_number"]

    bill_document = await db[BILLS_COLLECTION].find_one({"bill_number": bill_number})
    assert bill_document is not None
    assert bill_document["payment_status"] == "Paid"
    assert len(bill_document["items"]) == 1
    assert bill_document["items"][0]["item_id"] == item_id


@pytest.mark.asyncio
async def test_no_bill_retrieval_endpoint_exists(
    integration_app: tuple[AsyncClient, AsyncIOMotorDatabase],
) -> None:
    client, _db = integration_app

    response = await client.get("/bills")

    assert response.status_code == 404
