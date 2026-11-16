import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { CartProvider } from "../context/CartContext";
import { CartPanel } from "./CartPanel";

vi.mock("../api/client", () => {
  class ApiRequestError extends Error {
    readonly status: number;
    readonly errorCode: string;
    constructor(status: number, errorCode: string, message: string) {
      super(message);
      this.status = status;
      this.errorCode = errorCode;
    }
  }
  return {
    ApiRequestError,
    fetchCatalogue: vi.fn(),
    fetchCart: vi.fn(),
    addCartItem: vi.fn(),
    updateCartItemQuantity: vi.fn(),
    removeCartItem: vi.fn(),
    payCart: vi.fn(),
  };
});

import { fetchCart, removeCartItem, updateCartItemQuantity } from "../api/client";

const baseLineItem = {
  item_id: "ITEM-007",
  name: "Notebook - 200 pages",
  price: 45,
  quantity: 1,
  line_total: 45,
};

describe("CartPanel", () => {
  beforeEach(() => {
    vi.mocked(fetchCart).mockResolvedValue({ line_items: [baseLineItem], grand_total: 45 });
    vi.mocked(updateCartItemQuantity).mockResolvedValue({
      line_items: [{ ...baseLineItem, quantity: 1 }],
      grand_total: 45,
    });
    vi.mocked(removeCartItem).mockResolvedValue({ line_items: [], grand_total: 0 });
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it("shows the minimum-quantity hint and calls the API with the floored intent when decreasing at quantity 1", async () => {
    render(
      <CartProvider>
        <CartPanel />
      </CartProvider>,
    );

    await waitFor(() => expect(screen.getByText("Notebook - 200 pages")).toBeInTheDocument());
    expect(screen.getByText("Minimum quantity is 1. Use Remove to delete this item.")).toBeInTheDocument();

    fireEvent.click(screen.getByLabelText("Decrease quantity of Notebook - 200 pages"));

    await waitFor(() => expect(updateCartItemQuantity).toHaveBeenCalledWith("ITEM-007", 0));
    expect(screen.getByText("Minimum quantity is 1. Use Remove to delete this item.")).toBeInTheDocument();
  });

  it("shows an inline confirm step before removing a line item", async () => {
    render(
      <CartProvider>
        <CartPanel />
      </CartProvider>,
    );

    await waitFor(() => expect(screen.getByText("Notebook - 200 pages")).toBeInTheDocument());

    fireEvent.click(screen.getByText("Remove"));
    expect(screen.getByText("Remove this item?")).toBeInTheDocument();
    expect(removeCartItem).not.toHaveBeenCalled();

    fireEvent.click(screen.getByText("Confirm"));
    await waitFor(() => expect(removeCartItem).toHaveBeenCalledWith("ITEM-007"));
  });

  it("keys each cart line item by item_id so multiple items render as distinct rows", async () => {
    vi.mocked(fetchCart).mockResolvedValue({
      line_items: [
        baseLineItem,
        { item_id: "ITEM-010", name: "Sticky Notes - Pack of 3", price: 35, quantity: 3, line_total: 105 },
      ],
      grand_total: 150,
    });

    render(
      <CartProvider>
        <CartPanel />
      </CartProvider>,
    );

    await waitFor(() => expect(screen.getByText("Sticky Notes - Pack of 3")).toBeInTheDocument());
    expect(screen.getAllByRole("listitem")).toHaveLength(2);
  });
});
