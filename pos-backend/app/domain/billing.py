"""Billing domain service: Bill Number assignment and Bill/BillItem persistence.

pos-backend is the sole writer of the bills and bill_counters collections.
Bills are immutable once written: this module exposes only a creation path,
never an update or delete.
"""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument

from app.domain.cart import Cart

# Centralized collection names (mirrors the pattern used by app/seed/seeder.py
# for the items collection) so no other module needs to hardcode these strings.
BILLS_COLLECTION = "bills"
BILL_COUNTERS_COLLECTION = "bill_counters"
_COUNTER_ID = "bill_number_seq"


@dataclass
class BillItem:
    """A snapshotted line item embedded within a Bill (BR-005)."""

    item_id: str
    name: str
    price: float
    quantity: int
    line_total: float


@dataclass
class Bill:
    """An immutable record of a completed cash sale."""

    bill_number: int
    date_time: datetime
    items: list[BillItem]
    grand_total: float
    payment_status: str = "Paid"
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def to_document(self) -> dict[str, Any]:
        """Serialize to the MongoDB document shape stored in BILLS_COLLECTION."""
        return {
            "bill_number": self.bill_number,
            "date_time": self.date_time,
            "items": [
                {
                    "item_id": item.item_id,
                    "name": item.name,
                    "price": item.price,
                    "quantity": item.quantity,
                    "line_total": item.line_total,
                }
                for item in self.items
            ],
            "grand_total": self.grand_total,
            "payment_status": self.payment_status,
            "created_at": self.created_at,
        }


async def _next_bill_number(db: AsyncIOMotorDatabase) -> int:
    """Atomically increment the bill_counters singleton and return the new value.

    Uses find_one_and_update with $inc (Motor's equivalent of a SQL
    findAndModify) so concurrent payment requests can never receive the same
    bill_number (BR-006).
    """
    result = await db[BILL_COUNTERS_COLLECTION].find_one_and_update(
        {"_id": _COUNTER_ID},
        {"$inc": {"sequence_value": 1}},
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )
    return int(result["sequence_value"])


def _snapshot_bill_items(cart: Cart) -> list[BillItem]:
    """Snapshot the cart's current line items into immutable BillItems (BR-005)."""
    return [
        BillItem(
            item_id=line_item.item_id,
            name=line_item.name,
            price=line_item.price,
            quantity=line_item.quantity,
            line_total=line_item.line_total,
        )
        for line_item in cart.line_items.values()
    ]


async def create_bill(db: AsyncIOMotorDatabase, cart: Cart) -> Bill:
    """Assign the next sequential bill_number and persist a new Bill (REQ-BILL-001, REQ-BILL-002).

    Callers are responsible for validating the cart is non-empty before
    invoking this function (that guard lives in the payment endpoint, not
    here, per BR-004).
    """
    bill_number = await _next_bill_number(db)
    bill = Bill(
        bill_number=bill_number,
        date_time=datetime.now(UTC),
        items=_snapshot_bill_items(cart),
        grand_total=cart.grand_total,
    )
    await db[BILLS_COLLECTION].insert_one(bill.to_document())
    return bill


async def ensure_bill_indexes(db: AsyncIOMotorDatabase) -> None:
    """Create the unique index on bill_number (idempotent; safe to call on every startup)."""
    await db[BILLS_COLLECTION].create_index("bill_number", unique=True, name="idx_bills_bill_number")
