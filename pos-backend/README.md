# pos-backend

## Overview

`pos-backend` is the FastAPI service for the Basic POS Application (stationery shop). It owns the Item master-data catalogue, the in-memory Cart, and Bill/BillItem persistence in MongoDB. This service is built incrementally across the project's tech plan; this README reflects the state after **T-06: Bill counter and billing domain service**, which adds the atomic sequential Bill Number counter and the billing domain service that snapshots a Cart into a persisted Bill (not yet wired to an HTTP route — see T-07) on top of T-01–T-05's FastAPI entrypoint, MongoDB connectivity, master-data seeding/catalogue, and Cart domain/REST layer.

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
│   │   ├── cart.py            # Pure in-memory Cart/CartLineItem domain model (no I/O)
│   │   └── billing.py         # Atomic Bill Number counter + Bill/BillItem persistence service
│   ├── schemas/
│   │   ├── item.py           # ItemResponse Pydantic model (public catalogue shape)
│   │   ├── cart.py            # Cart request/response Pydantic models
│   │   └── bill.py             # Bill/BillItem response Pydantic models
│   ├── routers/
│   │   ├── catalogue.py       # GET /catalogue (read-only; no write routes registered)
│   │   └── cart.py             # POST/PATCH/DELETE /cart/items, GET /cart (process-wide Cart singleton)
│   └── seed/
│       ├── items_seed_data.py # Static 20-item stationery catalogue fixture
│       └── seeder.py          # Idempotent seed_items_if_empty() routine
├── tests/
│   ├── test_health.py        # Tests for the /health endpoint
│   ├── test_seeding.py       # Tests for idempotent master-data seeding
│   ├── test_catalogue_api.py # Tests for GET /catalogue and 405 on write verbs
│   ├── test_cart_domain.py   # Unit tests for the Cart domain model
│   ├── test_cart_api.py      # Tests for the Cart REST endpoints
│   └── test_billing_domain.py # Unit tests for Bill Number sequencing and Bill snapshotting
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

### `POST /cart/items`

Adds a catalogue item to the active cart at its `default_quantity`. The cart is a single process-wide, in-memory instance (no auth/session concept in this release).

**Request body**
```json
{"item_id": "ITEM-007"}
```

**Success response — `200 OK`**
```json
{"line_items": [{"item_id": "ITEM-007", "name": "Notebook - 200 pages", "price": 45.0, "quantity": 1, "line_total": 45.0}], "grand_total": 45.0}
```

**Failure response — `404 Not Found`**
```json
{"error_code": "ITEM_NOT_FOUND", "message": "The requested catalogue item does not exist."}
```

### `PATCH /cart/items/{item_id}`

Sets a cart line item's quantity. Values below 1 are silently floored to 1 (not an error, per BR-003).

**Request body**
```json
{"quantity": 4}
```

**Success response — `200 OK`**: updated `Cart`.

**Failure response — `404 Not Found`**
```json
{"error_code": "CART_ITEM_NOT_FOUND", "message": "The requested item is not currently in the cart."}
```

### `DELETE /cart/items/{item_id}`

Removes a line item from the cart entirely.

**Success response — `200 OK`**: updated `Cart`.

**Failure response — `404 Not Found`**
```json
{"error_code": "CART_ITEM_NOT_FOUND", "message": "The requested item is not currently in the cart."}
```

### `GET /cart`

Returns the current cart contents and running grand total. An empty cart returns `{"line_items": [], "grand_total": 0.0}` — this is the normal empty state, not an error.

`POST /payment` (wiring the billing domain service from this task to an HTTP route, with the empty-cart guard) is added in a subsequent task per the project's tech plan and will be documented here once it lands.
