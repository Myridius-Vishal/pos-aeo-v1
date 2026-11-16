import { useCallback, useState } from "react";
import type { Bill } from "../api/types";
import { useCart } from "../context/CartContext";
import styles from "./CartPanel.module.css";

function formatCurrency(amount: number): string {
  return amount.toFixed(2);
}

interface CartPanelProps {
  readonly onPaySuccess?: (bill: Bill) => void;
}

export function CartPanel({ onPaySuccess }: CartPanelProps): JSX.Element {
  const { cart, isLoading, error, updateQuantity, removeItem, pay } = useCart();
  const [confirmingRemoveItemId, setConfirmingRemoveItemId] = useState<string | undefined>(undefined);

  const handleDecrease = useCallback(
    (itemId: string, currentQuantity: number): void => {
      void updateQuantity(itemId, currentQuantity - 1);
    },
    [updateQuantity],
  );

  const handleIncrease = useCallback(
    (itemId: string, currentQuantity: number): void => {
      void updateQuantity(itemId, currentQuantity + 1);
    },
    [updateQuantity],
  );

  const handleRemoveConfirmed = useCallback(
    (itemId: string): void => {
      setConfirmingRemoveItemId(undefined);
      void removeItem(itemId);
    },
    [removeItem],
  );

  const handlePay = useCallback((): void => {
    pay()
      .then((bill) => {
        onPaySuccess?.(bill);
      })
      .catch(() => {
        // Failure is already surfaced via the CartContext `error` state below.
      });
  }, [pay, onPaySuccess]);

  return (
    <aside className={styles.panel} aria-label="Cart">
      <h2>Cart</h2>

      {error !== undefined && (
        <p className={styles.errorBanner} role="alert">
          {error}
        </p>
      )}

      {cart.line_items.length === 0 ? (
        <p className={styles.emptyText}>Your cart is empty. Add items from the catalogue to get started.</p>
      ) : (
        <ul className={styles.lineItemList}>
          {cart.line_items.map((lineItem) => (
            <li key={lineItem.item_id} className={styles.lineItem}>
              <div className={styles.lineItemHeader}>
                <span className={styles.lineItemName}>{lineItem.name}</span>
                <span className={styles.lineTotal}>{formatCurrency(lineItem.line_total)}</span>
              </div>

              <div className={styles.quantityRow}>
                <button
                  type="button"
                  className={styles.stepperButton}
                  aria-label={`Decrease quantity of ${lineItem.name}`}
                  disabled={isLoading}
                  onClick={() => handleDecrease(lineItem.item_id, lineItem.quantity)}
                >
                  −
                </button>
                <span className={styles.quantityValue}>{lineItem.quantity}</span>
                <button
                  type="button"
                  className={styles.stepperButton}
                  aria-label={`Increase quantity of ${lineItem.name}`}
                  disabled={isLoading}
                  onClick={() => handleIncrease(lineItem.item_id, lineItem.quantity)}
                >
                  +
                </button>
              </div>

              {lineItem.quantity === 1 && (
                <p className={styles.minQuantityHint}>
                  Minimum quantity is 1. Use Remove to delete this item.
                </p>
              )}

              {confirmingRemoveItemId === lineItem.item_id ? (
                <div className={styles.confirmRow} role="group" aria-label={`Confirm removal of ${lineItem.name}`}>
                  <span>Remove this item?</span>
                  <button
                    type="button"
                    className={styles.confirmButton}
                    onClick={() => handleRemoveConfirmed(lineItem.item_id)}
                  >
                    Confirm
                  </button>
                  <button
                    type="button"
                    className={styles.cancelButton}
                    onClick={() => setConfirmingRemoveItemId(undefined)}
                  >
                    Cancel
                  </button>
                </div>
              ) : (
                <button
                  type="button"
                  className={styles.removeButton}
                  onClick={() => setConfirmingRemoveItemId(lineItem.item_id)}
                >
                  Remove
                </button>
              )}
            </li>
          ))}
        </ul>
      )}

      <div className={styles.summaryRow}>
        <span>Grand total</span>
        <span className={styles.grandTotal}>{formatCurrency(cart.grand_total)}</span>
      </div>

      <button
        type="button"
        className={styles.payButton}
        disabled={cart.line_items.length === 0 || isLoading}
        onClick={handlePay}
      >
        Pay
      </button>
    </aside>
  );
}
