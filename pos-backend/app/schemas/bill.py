from pydantic import BaseModel, Field


class BillItemResponse(BaseModel):
    """Snapshotted line item embedded within a persisted Bill."""

    item_id: str
    name: str
    price: float
    quantity: int
    line_total: float


class BillResponse(BaseModel):
    """Public representation of a persisted, immutable Bill."""

    bill_number: int = Field(..., description="Unique sequential integer bill number")
    date_time: str = Field(..., description="ISO 8601 timestamp of the payment transaction")
    items: list[BillItemResponse]
    grand_total: float
    payment_status: str = Field(..., description="Fixed payment state; always 'Paid'")
