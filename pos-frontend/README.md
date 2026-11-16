# pos-frontend

## Overview

`pos-frontend` is the React 18 + TypeScript + Vite single-page application for the Basic POS Application (stationery shop). It is the sole caller of the `pos-backend` REST API and renders the Checkout and Payment Confirmation screens for the cashier. This README reflects the state after **T-08: Frontend scaffold, API client, and CartContext**, which establishes the Vite project, a runtime-validated (Zod) API client, React Router scaffolding, and the `CartContext` that will back the full Checkout experience built in later tasks (T-09–T-11).

## Prerequisites

- Node.js 20+ and npm
- A running `pos-backend` instance reachable at the URL configured below

## Project Structure

```
pos-frontend/
├── index.html                  # Vite HTML entry point
├── vite.config.ts              # Vite + Vitest configuration
├── tsconfig.json                # Strict TypeScript compiler options
├── tsconfig.node.json
├── package.json
├── Dockerfile                   # Multi-stage build served via nginx
├── src/
│   ├── main.tsx                 # React root bootstrap
│   ├── App.tsx                  # Router setup; current / route renders a minimal cart-aware home view
│   ├── setupTests.ts             # Vitest + Testing Library jest-dom setup
│   ├── vite-env.d.ts
│   ├── styles/
│   │   └── global.css           # Minimal baseline reset (full design tokens land in T-09)
│   ├── api/
│   │   ├── types.ts              # Zod schemas + inferred types (Item, CartState, Bill, ...)
│   │   └── client.ts             # fetch-based API client with runtime response validation
│   └── context/
│       └── CartContext.tsx       # CartProvider/useCart: cart state, add/update/remove/pay/refresh
└── (App.test.tsx, context/CartContext.test.tsx — Vitest + Testing Library tests)
```

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Base URL of the `pos-backend` service |

## Running Locally

```bash
cd pos-frontend
npm install
npm run dev
```

The app will be available at `http://localhost:3000` (configured in `vite.config.ts`). Ensure `pos-backend` is running and reachable at `VITE_API_BASE_URL` (set it in a `.env` file if different from the default).

## Running with Docker

```bash
cd pos-frontend
docker build -t pos-frontend .
docker run -p 8080:80 pos-frontend
```

The production build is served by nginx on port 80 inside the container.

## Running Tests

```bash
cd pos-frontend
npm test
```

Type-check the project with `npx tsc -b` (also run as part of `npm run build`).

## API Reference

This component is a consumer, not an author, of the API. See `pos-backend`'s README and the project's `api_document` artifact for the full contract. The API client in `src/api/client.ts` currently wraps:

- `fetchCatalogue()` — `GET /catalogue`
- `fetchCart()` — `GET /cart`
- `addCartItem(itemId)` — `POST /cart/items`
- `updateCartItemQuantity(itemId, quantity)` — `PATCH /cart/items/{item_id}`
- `removeCartItem(itemId)` — `DELETE /cart/items/{item_id}`
- `payCart()` — `POST /payment`

All responses are validated at runtime against Zod schemas in `src/api/types.ts`; a non-2xx response is surfaced as an `ApiRequestError` carrying the backend's `error_code` and `message`.

The Checkout and Payment Confirmation screens that consume this API client and `CartContext` are built in subsequent tasks per the project's tech plan and will be documented here as they land.
