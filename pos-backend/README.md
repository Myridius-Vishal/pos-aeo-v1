# pos-backend

## Overview

`pos-backend` is the FastAPI service for the Basic POS Application (stationery shop). It owns the Item master-data catalogue, the in-memory Cart, and Bill/BillItem persistence in MongoDB. This README reflects the state after **CR-002: Add search to the product catalogue** (T-03), which adds an optional `q` query parameter to `GET /catalogue` for case-insensitive substring name search; an absent, empty, or whitespace-only `q` leaves the endpoint's existing behavior unchanged.

## Prerequisites

- Python 3.13
- A running MongoDB instance (local or remote) reachable at the URI configured below — required for both normal operation and the integration test suite
- `pip` and (recommended) a virtual environment tool such as `venv`

## Project Structure

```
pos-backend/
├── app/
│   ├── main.py              # FastAPI app entrypoint, lifespan (seeds + ensures bill indexes), router registration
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
│   │   ├── catalogue.py       # GET /catalogue (read-only; optional `q` case-insensitive name search; no write routes registered)
│   │   ├── cart.py             # POST/PATCH/DELETE /cart/items, GET /cart (process-wide Cart singleton)
│   │   └── payment.py          # POST /payment (empty-cart guard, Bill persistence, cart clearing)
│   └── seed/
│       ├── items_seed_data.py # Static 20-item stationery catalogue fixture
│       └── seeder.py          # Idempotent seed_items_if_empty() routine
├── tests/
│   ├── test_health.py        # Tests for the /health endpoint
│   ├── test_seeding.py       # Unit tests for idempotent master-data seeding (fake DB)
│   ├── test_catalogue_api.py # Tests for GET /catalogue, `q` search filtering, blank-q equivalence, and 405 on write verbs (fake DB)
│   ├── test_cart_domain.py   # Unit tests for the Cart domain model
│   ├── test_cart_api.py      # Tests for the Cart REST endpoints (fake DB)
│   ├── test_billing_domain.py # Unit tests for Bill Number sequencing and Bill snapshotting (fake DB)
│   ├── test_payment_api.py   # Tests for POST /payment (fake DB)
│   ├── functional/
│   │   └── test_catalogue_search.py # Dedicated functional coverage for catalogue search and its scope boundaries
│   └── integration/
│       ├── conftest.py                    # Boots the real app lifespan against an isolated per-test MongoDB database
│       ├── test_seeding_idempotency.py    # Real-DB: seeding across two repeated startups stays at 20 Items
│       ├── test_master_data_readonly.py   # Real-DB: GET /catalogue 200, all 4 write verbs return 405
│       ├── test_payment_duplicate_guard.py # Real-DB: 2nd consecutive Pay returns 400, only 1 Bill persisted
│       └── test_bill_db_assertions.py     # Real-DB: DB-direct Bill verification; no retrieval endpoint exists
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

On startup, the app checks the `items` collection in MongoDB: if empty, it inserts the fixed 20-item stationery catalogue (seed data in `app/seed/items_seed_data.py`); if items already exist, seeding is skipped so restarts never duplicate the catalogue. It also ensures the unique index on `bills.bill_number` exists.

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

This runs both the fake-DB unit/functional tests and the `tests/integration/` suite. The integration suite requires a reachable MongoDB instance at `POS_MONGO_URI`; each integration test runs against its own isolated, auto-dropped database (named `pos_integration_test_<random>`) so tests never interfere with each other or with `POS_MONGO_DB_NAME`'s regular data.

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

Returns the stationery catalogue. Read-only: no corresponding POST/PUT/PATCH/DELETE route exists under `/catalogue`, so any such request returns `405 Method Not Allowed` with no Item document changed.

**Query parameters**

| Name | Required | Description |
| --- | --- | --- |
| `q` | No | Case-insensitive substring match against `Item.name`, matching anywhere in the name. An absent, empty, or whitespace-only `q` is treated as no filter and returns the full catalogue, identical to omitting `q` entirely. A non-blank `q` that matches no item returns an empty array (not an error). Matching is on the `name` field only — other fields such as price or item_id are not searched. |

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

### `POST /payment`

Pays the active cart in cash, converting it into a persisted, immutable Bill. Rejects an empty cart before any database write (BR-004); clears the cart only after the Bill is successfully persisted, so a persistence failure never silently discards an in-progress cart.

**Request body**: none required (cash-only, no tendered amount).

**Success response — `201 Created`**
```json
{"bill_number": 1042, "date_time": "2026-11-16T14:32:07Z", "items": [{"item_id": "ITEM-007", "name": "Notebook - 200 pages", "price": 45.0, "quantity": 3, "line_total": 135.0}], "grand_total": 135.0, "payment_status": "Paid"}
```

**Failure response — `400 Bad Request`** (empty cart)
```json
{"error_code": "EMPTY_CART", "message": "Cannot process payment: the cart has no items."}
```

**Failure response — `500 Internal Server Error`** (rare bill-number write conflict)
```json
{"error_code": "BILL_NUMBER_CONFLICT", "message": "A unique bill number could not be assigned due to a concurrent write conflict."}
```

This completes the backend's full API surface, including CR-002's catalogue search, and its test coverage per the project's tech plan.
