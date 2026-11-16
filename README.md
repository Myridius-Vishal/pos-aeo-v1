# Stationery POS

## Overview
Stationery POS is a point-of-sale application composed of two services:
- **pos-backend** — FastAPI service providing catalogue, cart, and payment APIs, backed by MongoDB.
- **pos-frontend** — React + Vite single-page application that consumes the backend API.

## Prerequisites
- Python 3.11+ with `pip`
- Node.js 18+ with `npm`
- MongoDB (reachable at the URI configured for the backend)
- Docker (optional, for containerized MongoDB/services)

## Quick Start

### 1. Start MongoDB
Ensure a MongoDB instance is running and reachable (e.g. via Docker: `docker run -d -p 27017:27017 --name mongodb mongo:8`).

### 2. Backend
```bash
cd pos-backend
pip install -r requirements.txt
POS_MONGO_URI="mongodb://localhost:27017" uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 3. Frontend
```bash
cd pos-frontend
npm install
npm run dev -- --host 0.0.0.0 --port 3000
```

## Services & URLs
| Service | URL | Description |
|---|---|---|
| pos-backend | http://localhost:8000 | REST API (catalogue, cart, payment) |
| pos-backend health | http://localhost:8000/health | Health check endpoint (verifies DB connectivity) |
| pos-frontend | http://localhost:3000 | Web application |

## Environment Variables

### pos-backend (prefix `POS_`)
| Variable | Default | Description |
|---|---|---|
| `POS_MONGO_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `POS_MONGO_DB_NAME` | `pos_db` | MongoDB database name |
| `POS_APP_NAME` | `POS Application API` | Application display name |
| `POS_APP_VERSION` | `v1` | Application version |

### pos-frontend
| Variable | Default | Description |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000` | Base URL the frontend uses to call pos-backend |

## Troubleshooting
- **Backend hangs on startup / `/health` returns `database: unreachable`**: MongoDB is not reachable at `POS_MONGO_URI`. Verify MongoDB is running and the URI/hostname is correct for your network (e.g. use the Docker service/container name instead of `localhost` when running in a container network).
- **Frontend shows a blank page or network errors calling the API**: Confirm `pos-backend` is running and reachable at the URL configured via `VITE_API_BASE_URL`, and that CORS is not being blocked (the backend allows all origins by default).
- **Port already in use**: Another process may be bound to 8000 or 3000; stop it or choose a different `--port` when starting the service.
