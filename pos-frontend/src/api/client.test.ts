import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { fetchCatalogue } from "./client";

const SEEDED_ITEM = { item_id: "ITEM-007", name: "Notebook - 200 pages", price: 45, default_quantity: 3 };

function stubFetchCapturingUrl(): { calls: string[] } {
  const calls: string[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (input: RequestInfo | URL) => {
      calls.push(String(input));
      return new Response(JSON.stringify([SEEDED_ITEM]), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    }),
  );
  return { calls };
}

describe("fetchCatalogue", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("calls GET /catalogue with no query string when search is omitted", async () => {
    const { calls } = stubFetchCapturingUrl();

    await fetchCatalogue();

    expect(calls).toHaveLength(1);
    expect(calls[0]).toMatch(/\/catalogue$/);
  });

  it("appends `q` with the trimmed, encoded search term when search is non-blank", async () => {
    const { calls } = stubFetchCapturingUrl();

    await fetchCatalogue("  note book ");

    expect(calls[0]).toContain("/catalogue?q=");
    expect(decodeURIComponent(calls[0].split("q=")[1])).toBe("note book");
  });

  it.each(["", "   "])(
    "does not append `q` when search is blank/whitespace-only (%j)",
    async (blankSearch) => {
      const { calls } = stubFetchCapturingUrl();

      await fetchCatalogue(blankSearch);

      expect(calls[0]).toMatch(/\/catalogue$/);
      expect(calls[0]).not.toContain("q=");
    },
  );
});
