import { render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";

describe("App", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = typeof input === "string" ? input : input.toString();
        if (url.includes("/catalogue")) {
          return new Response(JSON.stringify([]), {
            status: 200,
            headers: { "Content-Type": "application/json" },
          });
        }
        return new Response(JSON.stringify({ line_items: [], grand_total: 0 }), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        });
      }),
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("boots to the Checkout route (/) rendering the catalogue and cart panel", async () => {
    render(<App />);

    await waitFor(() => expect(screen.getByText("Stationery POS")).toBeInTheDocument());
    await waitFor(() =>
      expect(screen.getByText("No items available right now. Please refresh in a moment.")).toBeInTheDocument(),
    );
    expect(screen.getByText("Your cart is empty. Add items from the catalogue to get started.")).toBeInTheDocument();
  });
});
