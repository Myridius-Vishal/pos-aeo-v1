import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { CartProvider } from "../context/CartContext";
import { CatalogueGrid } from "./CatalogueGrid";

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

import { fetchCart, fetchCatalogue } from "../api/client";

const NOTEBOOK = { item_id: "ITEM-007", name: "Notebook - 200 pages", price: 45, default_quantity: 3 };
const STAPLER = { item_id: "ITEM-012", name: "Stapler - Standard", price: 90, default_quantity: 1 };
const ALL_ITEMS = [NOTEBOOK, STAPLER];

function renderCatalogueGrid(): void {
  render(
    <CartProvider>
      <CatalogueGrid />
    </CartProvider>,
  );
}

describe("CatalogueGrid search", () => {
  beforeEach(() => {
    vi.mocked(fetchCart).mockResolvedValue({ line_items: [], grand_total: 0 });
    vi.useFakeTimers({ shouldAdvanceTime: true });
  });

  afterEach(() => {
    vi.clearAllMocks();
    vi.useRealTimers();
  });

  it("narrows the displayed catalogue to items returned for the typed search text", async () => {
    vi.mocked(fetchCatalogue).mockResolvedValueOnce(ALL_ITEMS).mockResolvedValueOnce([NOTEBOOK]);

    renderCatalogueGrid();
    await waitFor(() => expect(screen.getByText("Stapler - Standard")).toBeInTheDocument());

    fireEvent.change(screen.getByLabelText("Search catalogue by item name"), { target: { value: "note" } });
    act(() => {
      vi.advanceTimersByTime(300);
    });

    await waitFor(() => expect(fetchCatalogue).toHaveBeenLastCalledWith("note"));
    await waitFor(() => expect(screen.queryByText("Stapler - Standard")).not.toBeInTheDocument());
    expect(screen.getByText("Notebook - 200 pages")).toBeInTheDocument();
  });

  it("restores the full catalogue when the search box is cleared or left as only spaces", async () => {
    vi.mocked(fetchCatalogue)
      .mockResolvedValueOnce(ALL_ITEMS)
      .mockResolvedValueOnce([NOTEBOOK])
      .mockResolvedValueOnce(ALL_ITEMS);

    renderCatalogueGrid();
    await waitFor(() => expect(screen.getByText("Stapler - Standard")).toBeInTheDocument());

    const input = screen.getByLabelText("Search catalogue by item name");
    fireEvent.change(input, { target: { value: "note" } });
    act(() => {
      vi.advanceTimersByTime(300);
    });
    await waitFor(() => expect(screen.queryByText("Stapler - Standard")).not.toBeInTheDocument());

    fireEvent.change(input, { target: { value: "   " } });
    act(() => {
      vi.advanceTimersByTime(300);
    });

    await waitFor(() => expect(fetchCatalogue).toHaveBeenLastCalledWith("   "));
    await waitFor(() => expect(screen.getByText("Stapler - Standard")).toBeInTheDocument());
    expect(screen.getByText("Notebook - 200 pages")).toBeInTheDocument();
  });

  it('renders "No items found" instead of item cards when a non-blank search matches nothing', async () => {
    vi.mocked(fetchCatalogue).mockResolvedValueOnce(ALL_ITEMS).mockResolvedValueOnce([]);

    renderCatalogueGrid();
    await waitFor(() => expect(screen.getByText("Stapler - Standard")).toBeInTheDocument());

    fireEvent.change(screen.getByLabelText("Search catalogue by item name"), {
      target: { value: "zzz-no-match-zzz" },
    });
    act(() => {
      vi.advanceTimersByTime(300);
    });

    await waitFor(() => expect(screen.getByText("No items found")).toBeInTheDocument());
    expect(screen.queryByText("Notebook - 200 pages")).not.toBeInTheDocument();
    expect(screen.queryByText("Stapler - Standard")).not.toBeInTheDocument();
  });
});
