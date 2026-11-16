from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.db import DatabaseDep
from app.domain.cart import Cart, CartItemNotFoundError
from app.schemas.cart import (
    AddCartItemRequest,
    CartLineItemResponse,
    CartResponse,
    UpdateCartItemQuantityRequest,
)
from app.seed.seeder import ITEMS_COLLECTION

router = APIRouter(tags=["cart"])

# Single process-wide Cart instance: this release has no multi-session/auth
# concept (REQ-CART-005), so one in-memory Cart per running pos-backend
# process is the correct scope.
_cart = Cart()


def get_cart() -> Cart:
    """FastAPI dependency returning the process-wide active Cart."""
    return _cart


CartDep = Annotated[Cart, Depends(get_cart)]


def _to_cart_response(cart: Cart) -> CartResponse:
    return CartResponse(
        line_items=[
            CartLineItemResponse(
                item_id=li.item_id,
                name=li.name,
                price=li.price,
                quantity=li.quantity,
                line_total=li.line_total,
            )
            for li in cart.line_items.values()
        ],
        grand_total=cart.grand_total,
    )


@router.post("/cart/items", response_model=CartResponse)
async def add_cart_item(payload: AddCartItemRequest, db: DatabaseDep, cart: CartDep) -> CartResponse:
    """Add a catalogue item to the cart at its default_quantity (REQ-CART-001)."""
    item_doc = await db[ITEMS_COLLECTION].find_one({"item_id": payload.item_id})
    if item_doc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "ITEM_NOT_FOUND", "message": "The requested catalogue item does not exist."},
        )

    cart.add_item(
        item_id=item_doc["item_id"],
        name=item_doc["name"],
        price=item_doc["price"],
        default_quantity=item_doc["default_quantity"],
    )
    return _to_cart_response(cart)


@router.patch("/cart/items/{item_id}", response_model=CartResponse)
async def update_cart_item_quantity(
    item_id: str, payload: UpdateCartItemQuantityRequest, cart: CartDep
) -> CartResponse:
    """Set a cart line item's quantity, floored at 1 (REQ-CART-002, BR-003)."""
    try:
        cart.set_quantity(item_id, payload.quantity)
    except CartItemNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "CART_ITEM_NOT_FOUND", "message": "The requested item is not currently in the cart."},
        ) from exc
    return _to_cart_response(cart)


@router.delete("/cart/items/{item_id}", response_model=CartResponse)
async def remove_cart_item(item_id: str, cart: CartDep) -> CartResponse:
    """Remove a line item from the cart entirely (REQ-CART-003)."""
    try:
        cart.remove_item(item_id)
    except CartItemNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error_code": "CART_ITEM_NOT_FOUND", "message": "The requested item is not currently in the cart."},
        ) from exc
    return _to_cart_response(cart)


@router.get("/cart", response_model=CartResponse)
async def get_cart_contents(cart: CartDep) -> CartResponse:
    """Return the current cart contents and running grand total (REQ-CART-004)."""
    return _to_cart_response(cart)
