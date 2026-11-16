from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db import DatabaseDep, close_client, get_client, ping_database
from app.domain.billing import ensure_bill_indexes
from app.routers.cart import router as cart_router
from app.routers.catalogue import router as catalogue_router
from app.routers.payment import router as payment_router
from app.seed.seeder import seed_items_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan: seed master data on startup, close Motor on shutdown."""
    settings = get_settings()
    client = get_client()
    db = client[settings.mongo_db_name]
    await seed_items_if_empty(db)
    await ensure_bill_indexes(db)
    yield
    await close_client()


settings = get_settings()
app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)
# pos-frontend and pos-backend are deployed as separate services (ADR-001 in
# system_architecture), so browser requests from pos-frontend's origin are
# cross-origin; there is no authentication in this release, so allowing any
# origin is acceptable here.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(catalogue_router)
app.include_router(cart_router)
app.include_router(payment_router)


@app.get("/health", tags=["health"])
async def health_check(db: DatabaseDep) -> dict[str, str]:
    """Report service health, including MongoDB connectivity."""
    try:
        await ping_database(db)
    except Exception as exc:  # noqa: BLE001 - surfaced as a 503 for the caller
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database unavailable: {exc}",
        ) from exc
    return {"status": "ok", "database": "reachable"}
