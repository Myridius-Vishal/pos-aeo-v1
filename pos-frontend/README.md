# pos-frontend

## Overview

`pos-frontend` is the React 18 + TypeScript + Vite single-page application for the Basic POS Application (stationery shop). It is the sole caller of the `pos-backend` REST API and renders the Checkout and Payment Confirmation screens for the cashier. This README reflects the state after **CR-002: Add search to the product catalogue** (T-10), which adds a debounced search box above the catalogue grid: it narrows the displayed items as the cashier types, restores the full catalogue when cleared or left blank/whitespace, and shows "No items found" for a non-blank search with no matches.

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
│   ├── App.tsx                  # Router setup: / (Checkout) and /confirmation/:bill_number (Payment Confirmation)
│   ├── setupTests.ts             # Vitest + Testing Library jest-dom setup
│   ├── vite-env.d.ts
│   ├── styles/
│   │   ├── tokens.css            # Design tokens: colors, typography, spacing, breakpoints
│   │   └── global.css            # Baseline reset + typography, focus-visible, reduced-motion support
│   ├── api/
│   │   ├── types.ts              # Zod schemas + inferred types (Item, CartState, Bill, ...)
│   │   ├── client.ts             # fetch-based API client with runtime response validation
│   │   └── client.test.ts        # Tests for fetchCatalogue's optional `q` search parameter handling
│   ├── context/
│   │   └── CartContext.tsx       # CartProvider/useCart: cart state, add/update/remove/pay/refresh
│   ├── components/
│   │   ├── CatalogueGrid.tsx     # Fetches /catalogue (debounced `q` search box included); renders Item cards with
│   │   │                          #   Add to Cart; loading/error/empty ("No items available"/"No items found") states
│   │   ├── CatalogueGrid.test.tsx # Tests for search narrowing, clear/blank restoring the full list, and no-match state
│   │   ├── CartPanel.tsx          # Cart line items, quantity steppers, Remove confirm, Pay confirm step,
│   │   │                          #   empty-cart/payment-failure banners, navigates to confirmation on success
│   │   └── BillSummaryCard.tsx    # Pure presentational Bill display with a Paid status badge (color + text)
│   └── screens/
│       ├── CheckoutScreen.tsx     # Composes CatalogueGrid + CartPanel into the two-column Checkout layout
│       └── ConfirmationScreen.tsx # Renders BillSummaryCard from route state; empty state if state is missing
└── (*.test.tsx / *.test.ts — Vitest + Testing Library tests for App, CartContext, CartPanel, ConfirmationScreen, the API client)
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

The app will be available at `http://localhost:3000` (configured in `vite.config.ts`). Ensure `pos-backend` is running and reachable at `VITE_API_BASE_URL` (set it in a `.env` file if different from the default); `pos-backend` enables permissive CORS so the two services can run on different origins/ports.

**Full cashier flow:** browse the catalogue (optionally narrowing it with the search box) → Add to Cart (sets default quantity) → adjust quantity (floored at 1 server-side, with a visible hint) or Remove (inline confirm) → click Pay → confirm the cash amount → on success, navigate to the Payment Confirmation screen showing the Bill number, itemized lines, grand total, and a Paid badge. Clicking Pay on an empty cart (or a failed payment) shows an inline banner instead of navigating.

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

This component is a consumer, not an author, of the API. See `pos-backend`'s README and the project's `api_document` artifact for the full contract. The API client in `src/api/client.ts` wraps:

- `fetchCatalogue(search?)` — `GET /catalogue`, or `GET /catalogue?q=<search>` when `search` is supplied and non-blank after trimming (consumed by `CatalogueGrid`)
- `fetchCart()` — `GET /cart` (consumed by `CartContext` on mount)
- `addCartItem(itemId)` — `POST /cart/items` (consumed by `CatalogueGrid`'s Add to Cart button)
- `updateCartItemQuantity(itemId, quantity)` — `PATCH /cart/items/{item_id}` (consumed by `CartPanel`'s quantity steppers)
- `removeCartItem(itemId)` — `DELETE /cart/items/{item_id}` (consumed by `CartPanel`'s Remove confirm step)
- `payCart()` — `POST /payment` (consumed by `CartPanel`'s Pay confirm step; on success the returned Bill is passed via router state to `/confirmation/:bill_number`)

All responses are validated at runtime against Zod schemas in `src/api/types.ts`; a non-2xx response is surfaced as an `ApiRequestError` carrying the backend's `error_code` and `message`. `CartPanel` maps `error_code: "EMPTY_CART"` to the UI copy "Your cart is empty — add an item before paying." and any other payment failure to "Payment couldn't be completed. Please try again."

This completes the `pos-frontend` application per the project's tech plan, including CR-002's catalogue search support in the API client and the Checkout screen.
