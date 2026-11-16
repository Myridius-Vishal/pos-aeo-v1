import { render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { CartProvider, useCart } from "./CartContext";

function CartProbe(): JSX.Element {
  const { cart, isLoading } = useCart();
  return (
    <div>
      <span data-testid="loading">{String(isLoading)}</span>
      <span data-testid="line-items-count">{cart.line_items.length}</span>
      <span data-testid="grand-total">{cart.grand_total}</span>
    </div>
  );
}

describe("CartContext", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response(JSON.stringify({ line_items: [], grand_total: 0 }), {
            status: 200,
            headers: { "Content-Type": "application/json" },
          }),
      ),
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("exposes an empty cart (line_items=[] and grand_total=0) once the initial fetch resolves", async () => {
    render(
      <CartProvider>
        <CartProbe />
      </CartProvider>,
    );

    await waitFor(() => expect(screen.getByTestId("loading").textContent).toBe("false"));

    expect(screen.getByTestId("line-items-count").textContent).toBe("0");
    expect(screen.getByTestId("grand-total").textContent).toBe("0");
  });
});
