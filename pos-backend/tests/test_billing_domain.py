import asyncio
from typing import Any

import pytest

from app.domain.billing import BILL_COUNTERS_COLLECTION, BILLS_COLLECTION, create_bill
from app.domain.cart import Cart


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
        doc = self._docs.get(doc_id)
        if doc is None:
            if not upsert:
                raise AssertionError("expected upsert=True")
            doc = {"_id": doc_id, "sequence_value": 0}
        increment = update["$inc"]["sequence_value"]
        doc = {**doc, "sequence_value": doc["sequence_value"] + increment}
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
            BILL_COUNTERS_COLLECTION: _FakeCounterCollection(),
            BILLS_COLLECTION: _FakeBillsCollection(),
        }

    def __getitem__(self, name: str) -> Any:
        return self._collections[name]


def _cart_with_two_items() -> Cart:
    cart = Cart()
    cart.add_item(item_id="ITEM-007", name="Notebook - 200 pages", price=45.0, default_quantity=1)
    cart.add_item(item_id="ITEM-010", name="Sticky Notes - Pack of 3", price=35.0, default_quantity=3)
    return cart


@pytest.mark.asyncio
async def test_create_bill_assigns_sequential_number_and_snapshots_items() -> None:
    db = _FakeDatabase()
    cart = _cart_with_two_items()

    bill = await create_bill(db, cart)  # type: ignore[arg-type]

    assert bill.bill_number == 1
    assert bill.payment_status == "Paid"
    assert bill.grand_total == pytest.approx(cart.grand_total)
    snapshotted_ids = {item.item_id for item in bill.items}
    assert snapshotted_ids == {"ITEM-007", "ITEM-010"}
    for item in bill.items:
        assert item.line_total == pytest.approx(item.price * item.quantity)


@pytest.mark.asyncio
async def test_second_sequential_call_produces_a_strictly_incremented_bill_number() -> None:
    db = _FakeDatabase()

    first = await create_bill(db, _cart_with_two_items())  # type: ignore[arg-type]
    second = await create_bill(db, _cart_with_two_items())  # type: ignore[arg-type]

    assert second.bill_number == first.bill_number + 1


@pytest.mark.asyncio
async def test_concurrent_create_bill_calls_never_produce_duplicate_bill_numbers() -> None:
    db = _FakeDatabase()

    results = await asyncio.gather(*[create_bill(db, _cart_with_two_items()) for _ in range(20)])  # type: ignore[arg-type]

    bill_numbers = [bill.bill_number for bill in results]
    assert len(bill_numbers) == len(set(bill_numbers))
