import re

from fastapi import APIRouter, HTTPException, Query, status
from typing import Annotated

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

QParam = Annotated[
    str | None,
    Query(
        description=(
            "Optional case-insensitive substring match against Item.name, matching "
            "anywhere in the name. When `q` is omitted, an empty string, or contains "
            "only whitespace, it is treated as no filter and all items are returned "
            "unchanged."
        ),
    ),
]


@router.get("/catalogue", response_model=list[ItemResponse])
async def list_catalogue(db: DatabaseDep, q: QParam = None) -> list[ItemResponse]:
    """Return the stationery catalogue. Read-only: no write routes exist
    under /catalogue, so FastAPI returns 405 for any other HTTP method here.

    When `q` is supplied and non-blank (after trimming), the result is
    filtered to items whose name contains `q` as a case-insensitive
    substring anywhere in the name. An absent, empty, or whitespace-only
    `q` returns the full, unfiltered catalogue -- identical to not passing
    `q` at all.
    """
    query: dict = {}
    trimmed = q.strip() if isinstance(q, str) else None
    if trimmed:
        query["name"] = {"$regex": re.escape(trimmed), "$options": "i"}

    try:
        cursor = db[ITEMS_COLLECTION].find(query, _CATALOGUE_PROJECTION)
        documents = await cursor.to_list(length=None)
    except Exception as exc:  # noqa: BLE001 - never leak internal detail
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error_code": "INTERNAL_ERROR", "message": "An unexpected error occurred. Please try again."},
        ) from exc

    return [ItemResponse(**doc) for doc in documents]
