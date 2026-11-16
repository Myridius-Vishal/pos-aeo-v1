# pos-backend

## Overview

`pos-backend` is the FastAPI service for the Basic POS Application (stationery shop). It owns the Item master-data catalogue, the in-memory Cart, and Bill/BillItem persistence in MongoDB. This service is built incrementally across the project's tech plan; this README reflects the state after **T-01: Backend scaffold and MongoDB connectivity**, which provides the FastAPI entrypoint, configuration, async MongoDB (Motor) client wrapper, and a `/health` endpoint.

## Prerequisites

- Python 3.13
- A running MongoDB instance (local or remote) reachable at the URI configured below
- `pip` and (recommended) a virtual environment tool such as `venv`

## Project Structure

```
pos-backend/
├── app/
│   ├── main.py       # FastAPI app entrypoint, lifespan, /health route
│   ├── config.py      # Pydantic Settings (env-driven configuration)
│   └── db.py          # Motor client wrapper and get_database dependency
├── tests/
│   └── test_health.py # Tests for the /health endpoint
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

Further endpoints (`/catalogue`, `/cart/*`, `/payment`) are added in subsequent tasks per the project's tech plan and will be documented here as they land.
