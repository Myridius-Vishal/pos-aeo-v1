import type { Bill, CartState, Item } from "./types";
import { ApiErrorDetailSchema, BillSchema, CartStateSchema, ItemSchema } from "./types";
import { z } from "zod";

const API_BASE_URL: string = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export class ApiRequestError extends Error {
  readonly status: number;
  readonly errorCode: string;

  constructor(status: number, errorCode: string, message: string) {
    super(message);
    this.name = "ApiRequestError";
    this.status = status;
    this.errorCode = errorCode;
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

async function parseJsonSafely(response: Response): Promise<unknown> {
  try {
    return await response.json();
  } catch {
    return undefined;
  }
}

async function request<T>(path: string, init: RequestInit, schema: z.ZodType<T>): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
      ...init.headers,
    },
  });

  if (!response.ok) {
    const body = await parseJsonSafely(response);
    const detail = isRecord(body) ? body.detail : undefined;
    const parsedError = ApiErrorDetailSchema.safeParse(detail);
    if (parsedError.success) {
      throw new ApiRequestError(response.status, parsedError.data.error_code, parsedError.data.message);
    }
    throw new ApiRequestError(
      response.status,
      "UNKNOWN_ERROR",
      "An unexpected error occurred. Please try again.",
    );
  }

  const json = await parseJsonSafely(response);
  const parsed = schema.safeParse(json);
  if (!parsed.success) {
    throw new Error("Received an unexpected response shape from the server.");
  }
  return parsed.data;
}

/**
 * Fetch the catalogue. When `search` is a non-blank string (after trimming),
 * it is forwarded as the `q` query parameter for a case-insensitive substring
 * match against item name; an absent, empty, or whitespace-only `search` is
 * never sent, so the backend's unfiltered behavior is preserved exactly.
 */
export async function fetchCatalogue(search?: string): Promise<readonly Item[]> {
  const trimmed = search?.trim();
  const path = trimmed ? `/catalogue?q=${encodeURIComponent(trimmed)}` : "/catalogue";
  return request(path, { method: "GET" }, z.array(ItemSchema));
}

export async function fetchCart(): Promise<CartState> {
  return request("/cart", { method: "GET" }, CartStateSchema);
}

export async function addCartItem(itemId: string): Promise<CartState> {
  return request(
    "/cart/items",
    { method: "POST", body: JSON.stringify({ item_id: itemId }) },
    CartStateSchema,
  );
}

export async function updateCartItemQuantity(itemId: string, quantity: number): Promise<CartState> {
  return request(
    `/cart/items/${encodeURIComponent(itemId)}`,
    { method: "PATCH", body: JSON.stringify({ quantity }) },
    CartStateSchema,
  );
}

export async function removeCartItem(itemId: string): Promise<CartState> {
  return request(`/cart/items/${encodeURIComponent(itemId)}`, { method: "DELETE" }, CartStateSchema);
}

export async function payCart(): Promise<Bill> {
  return request("/payment", { method: "POST" }, BillSchema);
}
