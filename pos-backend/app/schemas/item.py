from pydantic import BaseModel, ConfigDict, Field


class ItemResponse(BaseModel):
    """Public representation of a catalogue Item (no internal Mongo fields)."""

    model_config = ConfigDict(from_attributes=True)

    item_id: str = Field(..., description="Business identifier, e.g. ITEM-007")
    name: str = Field(..., description="Display name of the stationery item")
    price: float = Field(..., gt=0, description="Unit price")
    default_quantity: int = Field(..., ge=1, description="Quantity applied when added to a cart")
