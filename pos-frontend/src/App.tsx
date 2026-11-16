import { BrowserRouter, Route, Routes } from "react-router-dom";
import { CartProvider } from "./context/CartContext";
import { useCart } from "./context/CartContext";

function formatCurrency(amount: number): string {
  return amount.toFixed(2);
}

function Home(): JSX.Element {
  const { cart, isLoading } = useCart();

  return (
    <main>
      <h1>Stationery POS</h1>
      <p>{isLoading ? "Loading cart…" : `Cart total: ${formatCurrency(cart.grand_total)}`}</p>
      <p>{cart.line_items.length} item(s) in cart.</p>
    </main>
  );
}

export function App(): JSX.Element {
  return (
    <CartProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Home />} />
        </Routes>
      </BrowserRouter>
    </CartProvider>
  );
}
