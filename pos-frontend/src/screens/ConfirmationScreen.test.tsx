import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { ConfirmationScreen } from "./ConfirmationScreen";

const bill = {
  bill_number: 1042,
  date_time: "2026-11-16T14:32:07Z",
  items: [{ item_id: "ITEM-007", name: "Notebook - 200 pages", price: 45, quantity: 1, line_total: 45 }],
  grand_total: 45,
  payment_status: "Paid" as const,
};

describe("ConfirmationScreen", () => {
  it("renders the Bill summary with a Paid badge when valid bill state is present", () => {
    render(
      <MemoryRouter initialEntries={[{ pathname: "/confirmation/1042", state: { bill } }]}>
        <Routes>
          <Route path="/confirmation/:bill_number" element={<ConfirmationScreen />} />
        </Routes>
      </MemoryRouter>,
    );

    expect(screen.getByText("Payment Confirmed")).toBeInTheDocument();
    expect(screen.getByText("Bill #1042")).toBeInTheDocument();
    expect(screen.getByText("Paid")).toBeInTheDocument();
  });

  it("shows the empty state when no bill state is present (e.g. direct navigation)", () => {
    render(
      <MemoryRouter initialEntries={["/confirmation/1042"]}>
        <Routes>
          <Route path="/confirmation/:bill_number" element={<ConfirmationScreen />} />
        </Routes>
      </MemoryRouter>,
    );

    expect(screen.getByText("No confirmed bill to display")).toBeInTheDocument();
  });
});
