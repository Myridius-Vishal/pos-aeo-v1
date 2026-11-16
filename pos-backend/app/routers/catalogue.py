from fastapi import APIRouter, HTTPException, status

from app.db import DatabaseDep
from app.schemas.item import ItemResponse
from app.seed.seeder import ITEMS_COLLECTION

router = APIRouter(tags=["catalogue"])

# Project only the business fields the client needs; excludes Mongo's _id and
# the seed-only created_at audit field at the database level.
_CATALOGUE_PROJECTION = {
    "_id": 0,
    "item_id": 1,
    "name": 1,
    "price": 1,
    "default_quantity": 1,
}


@router.get("/catalogue", response_model=list[ItemResponse])
async def list_catalogue(db: DatabaseDep) -> list[ItemResponse]:
    """Return the full stationery catalogue. Read-only: no write routes exist
    under /catalogue, so FastAPI returns 405 for any other HTTP method here.
    """
    try:
        cursor = db[ITEMS_COLLECTION].find({}, _CATALOGUE_PROJECTION)
        documents = await cursor.to_list(length=None)
    except Exception as exc:  # noqa: BLE001 - never leak internal detail
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "INTERNAL_ERROR", "message": "An unexpected error occurred. Please try again."},
        ) from exc

    return [ItemResponse(**doc) for doc in documents]
