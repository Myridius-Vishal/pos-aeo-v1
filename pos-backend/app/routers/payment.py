from fastapi import APIRouter, HTTPException, status

from app.db import DatabaseDep
from app.domain.billing import create_bill
from app.routers.cart import CartDep
from app.schemas.bill import BillItemResponse, BillResponse

router = APIRouter(tags=["payment"])


@router.post("/payment", response_model=BillResponse, status_code=status.HTTP_201_CREATED)
async def pay_cart(db: DatabaseDep, cart: CartDep) -> BillResponse:
    """Pay the active cart in cash, converting it into a persisted Bill.

    Validates the cart is non-empty before any database write (BR-004); an
    empty cart is rejected with 400 EMPTY_CART and no Bill is created. On
    success, the Bill is persisted with a unique sequential bill_number
    (REQ-BILL-001) and the cart is cleared only after that persistence
    succeeds (REQ-BILL-003), so a failure never silently discards an
    in-progress cart.
    """
    if cart.is_empty:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error_code": "EMPTY_CART", "message": "Cannot process payment: the cart has no items."},
        )

    try:
        bill = await create_bill(db, cart)
    except Exception as exc:  # noqa: BLE001 - never leak internal detail
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error_code": "BILL_NUMBER_CONFLICT",
                "message": "A unique bill number could not be assigned due to a concurrent write conflict.",
            },
        ) from exc

    cart.clear()

    return BillResponse(
        bill_number=bill.bill_number,
        date_time=bill.date_time.isoformat(),
        items=[
            BillItemResponse(
                item_id=item.item_id,
                name=item.name,
                price=item.price,
                quantity=item.quantity,
                line_total=item.line_total,
            )
            for item in bill.items
        ],
        grand_total=bill.grand_total,
        payment_status=bill.payment_status,
    )
