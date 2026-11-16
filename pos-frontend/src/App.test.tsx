import { render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";

describe("App", () => {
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

  it("boots to the Checkout route (/) and shows the Stationery POS heading", async () => {
    render(<App />);

    await waitFor(() => expect(screen.getByText("Stationery POS")).toBeInTheDocument());
    expect(screen.getByText("0 item(s) in cart.")).toBeInTheDocument();
  });
});
