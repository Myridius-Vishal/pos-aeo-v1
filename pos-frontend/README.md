# pos-frontend

## Overview

`pos-frontend` is the React 18 + TypeScript + Vite single-page application for the Basic POS Application (stationery shop). It is the sole caller of the `pos-backend` REST API and renders the Checkout and Payment Confirmation screens for the cashier. This README reflects the state after **T-10: CatalogueGrid and CartPanel components**, which builds the full Checkout screen (catalogue browsing + cart management) on top of T-09's design tokens and T-08's API client/`CartContext`.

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
│   ├── main.tsx                 # React root bootstrap; imports styles/global.css
│   ├── App.tsx                  # Router setup; / renders CheckoutScreen
│   ├── setupTests.ts             # Vitest + Testing Library jest-dom setup
│   ├── vite-env.d.ts
│   ├── styles/
│   │   ├── tokens.css            # Design tokens: colors, typography, spacing, breakpoints
│   │   └── global.css            # Baseline reset + typography, focus-visible, reduced-motion support
│   ├── api/
│   │   ├── types.ts              # Zod schemas + inferred types (Item, CartState, Bill, ...)
│   │   └── client.ts             # fetch-based API client with runtime response validation
│   ├── context/
│   │   └── CartContext.tsx       # CartProvider/useCart: cart state, add/update/remove/pay/refresh
│   ├── components/
│   │   ├── CatalogueGrid.tsx     # Fetches /catalogue; renders Item cards with Add to Cart; loading/error/empty states
│   │   └── CartPanel.tsx          # Renders cart line items (keyed by item_id) with quantity steppers,
│   │                               #   minimum-quantity hint, inline Remove confirm, grand total, and Pay button
│   └── screens/
│       └── CheckoutScreen.tsx     # Composes CatalogueGrid + CartPanel into the two-column Checkout layout
└── (*.test.tsx — Vitest + Testing Library tests for App, CartContext, CartPanel)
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

The app will be available at `http://localhost:3000` (configured in `vite.config.ts`). Ensure `pos-backend` is running and reachable at `VITE_API_BASE_URL` (set it in a `.env` file if different from the default). The Checkout screen loads the catalogue and current cart on mount; adding an item sets its quantity to the catalogue's `default_quantity`, decreasing below 1 is floored server-side (with a visible hint), and removing a line item requires an inline confirm step.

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

- `fetchCatalogue()` — `GET /catalogue` (consumed by `CatalogueGrid`)
- `fetchCart()` — `GET /cart` (consumed by `CartContext` on mount)
- `addCartItem(itemId)` — `POST /cart/items` (consumed by `CatalogueGrid`'s Add to Cart button)
- `updateCartItemQuantity(itemId, quantity)` — `PATCH /cart/items/{item_id}` (consumed by `CartPanel`'s quantity steppers)
- `removeCartItem(itemId)` — `DELETE /cart/items/{item_id}` (consumed by `CartPanel`'s Remove confirm step)
- `payCart()` — `POST /payment` (consumed by `CartPanel`'s Pay button)

All responses are validated at runtime against Zod schemas in `src/api/types.ts`; a non-2xx response is surfaced as an `ApiRequestError` carrying the backend's `error_code` and `message`.

The Payment Confirmation screen (navigation after a successful Pay, plus the empty-cart banner) is built in a subsequent task per the project's tech plan and will be documented here once it lands.
