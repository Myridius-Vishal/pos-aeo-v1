import type { ReactNode } from "react";
import { createContext, useCallback, useContext, useEffect, useState } from "react";
import {
  ApiRequestError,
  addCartItem,
  fetchCart,
  payCart,
  removeCartItem,
  updateCartItemQuantity,
} from "../api/client";
import type { Bill, CartState } from "../api/types";
import { EMPTY_CART_STATE } from "../api/types";

interface CartContextValue {
  readonly cart: CartState;
  readonly isLoading: boolean;
  readonly error: string | undefined;
  readonly refresh: () => Promise<void>;
  readonly addItem: (itemId: string) => Promise<void>;
  readonly updateQuantity: (itemId: string, quantity: number) => Promise<void>;
  readonly removeItem: (itemId: string) => Promise<void>;
  readonly pay: () => Promise<Bill>;
}

const CartContext = createContext<CartContextValue | undefined>(undefined);

function describeError(err: unknown): string {
  if (err instanceof ApiRequestError) {
    return err.message;
  }
  return "An unexpected error occurred. Please try again.";
}

export function CartProvider({ children }: { readonly children: ReactNode }): JSX.Element {
  const [cart, setCart] = useState<CartState>(EMPTY_CART_STATE);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | undefined>(undefined);

  const refresh = useCallback(async (): Promise<void> => {
    setIsLoading(true);
    setError(undefined);
    try {
      const next = await fetchCart();
      setCart(next);
    } catch (err: unknown) {
      setError(describeError(err));
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const addItem = useCallback(async (itemId: string): Promise<void> => {
    setIsLoading(true);
    setError(undefined);
    try {
      const next = await addCartItem(itemId);
      setCart(next);
    } catch (err: unknown) {
      setError(describeError(err));
    } finally {
      setIsLoading(false);
    }
  }, []);

  const updateQuantity = useCallback(async (itemId: string, quantity: number): Promise<void> => {
    setIsLoading(true);
    setError(undefined);
    try {
      const next = await updateCartItemQuantity(itemId, quantity);
      setCart(next);
    } catch (err: unknown) {
      setError(describeError(err));
    } finally {
      setIsLoading(false);
    }
  }, []);

  const removeItem = useCallback(async (itemId: string): Promise<void> => {
    setIsLoading(true);
    setError(undefined);
    try {
      const next = await removeCartItem(itemId);
      setCart(next);
    } catch (err: unknown) {
      setError(describeError(err));
    } finally {
      setIsLoading(false);
    }
  }, []);

  const pay = useCallback(async (): Promise<Bill> => {
    setIsLoading(true);
    setError(undefined);
    try {
      const bill = await payCart();
      setCart(EMPTY_CART_STATE);
      return bill;
    } catch (err: unknown) {
      setError(describeError(err));
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const value: CartContextValue = {
    cart,
    isLoading,
    error,
    refresh,
    addItem,
    updateQuantity,
    removeItem,
    pay,
  };

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart(): CartContextValue {
  const ctx = useContext(CartContext);
  if (ctx === undefined) {
    throw new Error("useCart must be used within a CartProvider");
  }
  return ctx;
}
