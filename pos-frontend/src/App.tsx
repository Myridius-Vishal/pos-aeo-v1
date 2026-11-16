import { BrowserRouter, Route, Routes } from "react-router-dom";
import { CartProvider } from "./context/CartContext";
import { CheckoutScreen } from "./screens/CheckoutScreen";
import { ConfirmationScreen } from "./screens/ConfirmationScreen";

export function App(): JSX.Element {
  return (
    <CartProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<CheckoutScreen />} />
          <Route path="/confirmation/:bill_number" element={<ConfirmationScreen />} />
        </Routes>
      </BrowserRouter>
    </CartProvider>
  );
}
