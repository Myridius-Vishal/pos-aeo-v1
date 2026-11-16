# pos-backend

## Overview

`pos-backend` is the FastAPI service for the Basic POS Application (stationery shop). It owns the Item master-data catalogue, the in-memory Cart, and Bill/BillItem persistence in MongoDB. This service is built incrementally across the project's tech plan; this README reflects the state after **T-04: Cart domain model**, which adds the in-process `Cart`/`CartLineItem` domain logic (not yet wired to any HTTP route — see T-05) on top of T-01's FastAPI entrypoint/MongoDB connectivity, T-02's idempotent master-data seeding, and T-03's `GET /catalogue` endpoint.

## Prerequisites

- Python 3.13
- A running MongoDB instance (local or remote) reachable at the URI configured below
- `pip` and (recommended) a virtual environment tool such as `venv`

## Project Structure

```
pos-backend/
├── app/
│   ├── main.py              # FastAPI app entrypoint, lifespan (seeds on startup), router registration
│   ├── config.py            # Pydantic Settings (env-driven configuration)
│   ├── db.py                 # Motor client wrapper and get_database dependency
│   ├── domain/
│   │   └── cart.py            # Pure in-memory Cart/CartLineItem domain model (no I/O)
│   ├── schemas/
│   │   ├── item.py           # ItemResponse Pydantic model (public catalogue shape)
│   │   └── cart.py            # Cart request/response Pydantic models (for the REST layer in T-05)
│   ├── routers/
│   │   └── catalogue.py       # GET /catalogue (read-only; no write routes registered)
│   └── seed/
│       ├── items_seed_data.py # Static 20-item stationery catalogue fixture
│       └── seeder.py          # Idempotent seed_items_if_empty() routine
├── tests/
│   ├── test_health.py        # Tests for the /health endpoint
│   ├── test_seeding.py       # Tests for idempotent master-data seeding
│   ├── test_catalogue_api.py # Tests for GET /catalogue and 405 on write verbs
│   └── test_cart_domain.py   # Unit tests for the Cart domain model
├── requirements.txt
├── pytest.ini
├── Dockerfile
└── .dockerignore
```

## Environment Variables

All variables are prefixed `POS_` and optionally loaded from a `.env` file in this directory.

| Variable | Default | Description |
| --- | --- | --- |
| `POS_MONGO_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `POS_MONGO_DB_NAME` | `pos_db` | Database name used within the MongoDB instance |
| `POS_APP_NAME` | `POS Application API` | OpenAPI title |
| `POS_APP_VERSION` | `v1` | OpenAPI version string |

## Running Locally

```bash
cd pos-backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

On startup, the app checks the `items` collection in MongoDB: if empty, it inserts the fixed 20-item stationery catalogue (seed data in `app/seed/items_seed_data.py`); if items already exist, seeding is skipped so restarts never duplicate the catalogue.

The API will be available at `http://localhost:8000`, with interactive docs at `http://localhost:8000/docs`.

## Running with Docker

```bash
cd pos-backend
docker build -t pos-backend .
docker run -p 8000:8000 -e POS_MONGO_URI="mongodb://host.docker.internal:27017" pos-backend
```

## Running Tests

```bash
cd pos-backend
source .venv/bin/activate
pytest
```

## API Reference

### `GET /health`

Checks service and database connectivity.

**Success response — `200 OK`**
```json
{"status": "ok", "database": "reachable"}
```

**Failure response — `503 Service Unavailable`**
```json
{"detail": "Database unavailable: <error detail>"}
```

### `GET /catalogue`

Returns the full 20-item stationery catalogue. Read-only: no corresponding POST/PUT/PATCH/DELETE route exists under `/catalogue`, so any such request returns `405 Method Not Allowed` with no Item document changed.

**Success response — `200 OK`**
```json
[
  {"item_id": "ITEM-007", "name": "Notebook - 200 pages", "price": 45.0, "default_quantity": 1}
]
```

**Failure response — `500 Internal Server Error`** (unexpected database error; no internal detail is leaked)
```json
{"error_code": "INTERNAL_ERROR", "message": "An unexpected error occurred. Please try again."}
```

Cart REST endpoints (`POST /cart/items`, `PATCH /cart/items/{item_id}`, `DELETE /cart/items/{item_id}`, `GET /cart`) and `POST /payment` are added in subsequent tasks per the project's tech plan and will be documented here as they land.
