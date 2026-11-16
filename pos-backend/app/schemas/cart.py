from pydantic import BaseModel, Field


class AddCartItemRequest(BaseModel):
    """Request body for POST /cart/items."""

    item_id: str = Field(..., description="Business identifier of the catalogue item to add")


class UpdateCartItemQuantityRequest(BaseModel):
    """Request body for PATCH /cart/items/{item_id}."""

    quantity: int = Field(..., description="Target quantity; values below 1 are floored to 1")


class CartLineItemResponse(BaseModel):
    """Public representation of a single cart line item."""

    item_id: str
    name: str
    price: float
    quantity: int
    line_total: float


class CartResponse(BaseModel):
    """Public representation of the active cart."""

    line_items: list[CartLineItemResponse]
    grand_total: float
