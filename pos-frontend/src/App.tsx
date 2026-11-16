import { BrowserRouter, Route, Routes } from "react-router-dom";
import { CartProvider } from "./context/CartContext";
import { CheckoutScreen } from "./screens/CheckoutScreen";

export function App(): JSX.Element {
  return (
    <CartProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<CheckoutScreen />} />
        </Routes>
      </BrowserRouter>
    </CartProvider>
  );
}
