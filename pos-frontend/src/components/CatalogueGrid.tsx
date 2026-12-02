import { useCallback, useEffect, useRef, useState } from "react";
import { ApiRequestError, fetchCatalogue } from "../api/client";
import type { Item } from "../api/types";
import { useCart } from "../context/CartContext";
import styles from "./CatalogueGrid.module.css";

const SEARCH_DEBOUNCE_MS = 250;

function formatCurrency(amount: number): string {
  return amount.toFixed(2);
}

export function CatalogueGrid(): JSX.Element {
  const { addItem, isLoading: isCartLoading } = useCart();
  const [items, setItems] = useState<readonly Item[] | undefined>(undefined);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | undefined>(undefined);
  const [searchText, setSearchText] = useState<string>("");
  const debounceTimer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);

  const loadCatalogue = useCallback(async (search: string): Promise<void> => {
    setIsLoading(true);
    setError(undefined);
    try {
      const next = await fetchCatalogue(search);
      setItems(next);
    } catch (err: unknown) {
      setItems(undefined);
      setError(
        err instanceof ApiRequestError
          ? "Unable to load the catalogue. Tap to retry."
          : "Unable to load the catalogue. Tap to retry.",
      );
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Initial load: the full, unfiltered catalogue.
  useEffect(() => {
    void loadCatalogue("");
  }, [loadCatalogue]);

  const handleSearchChange = useCallback(
    (event: React.ChangeEvent<HTMLInputElement>): void => {
      const nextValue = event.target.value;
      setSearchText(nextValue);

      if (debounceTimer.current !== undefined) {
        clearTimeout(debounceTimer.current);
      }
      debounceTimer.current = setTimeout(() => {
        void loadCatalogue(nextValue);
      }, SEARCH_DEBOUNCE_MS);
    },
    [loadCatalogue],
  );

  useEffect(() => {
    return () => {
      if (debounceTimer.current !== undefined) {
        clearTimeout(debounceTimer.current);
      }
    };
  }, []);

  const isSearchActive = searchText.trim().length > 0;

  const searchBox = (
    <div className={styles.searchRow}>
      <label htmlFor="catalogue-search" className={styles.searchLabel}>
        Search catalogue by item name
      </label>
      <input
        id="catalogue-search"
        type="search"
        className={styles.searchInput}
        placeholder="e.g. notebook"
        value={searchText}
        onChange={handleSearchChange}
        autoComplete="off"
      />
    </div>
  );

  if (isLoading) {
    return (
      <section className={styles.wrapper} aria-busy="true">
        <h2>Catalogue</h2>
        {searchBox}
        <p className={styles.statusText}>Loading catalogue…</p>
        <ul className={styles.grid}>
          {Array.from({ length: 6 }, (_, index) => (
            // eslint-disable-next-line react/no-array-index-key -- fixed-length loading indicator, not data
            <li key={`skeleton-${index}`} className={styles.skeletonCard} aria-hidden="true" />
          ))}
        </ul>
      </section>
    );
  }

  if (error !== undefined) {
    return (
      <section className={styles.wrapper}>
        <h2>Catalogue</h2>
        {searchBox}
        <p className={styles.errorText} role="alert">
          {error}
        </p>
        <button type="button" className={styles.retryButton} onClick={() => void loadCatalogue(searchText)}>
          Retry
        </button>
      </section>
    );
  }

  if (items === undefined || items.length === 0) {
    return (
      <section className={styles.wrapper}>
        <h2>Catalogue</h2>
        {searchBox}
        <p className={styles.statusText} role="status">
          {isSearchActive
            ? "No items found"
            : "No items available right now. Please refresh in a moment."}
        </p>
      </section>
    );
  }

  return (
    <section className={styles.wrapper}>
      <h2>Catalogue</h2>
      {searchBox}
      <ul className={styles.grid}>
        {items.map((item) => (
          <li key={item.item_id} className={styles.card}>
            <span className={styles.itemName}>{item.name}</span>
            <span className={styles.itemMeta}>
              <span className={styles.price}>{formatCurrency(item.price)}</span>
              <span>Default qty: {item.default_quantity}</span>
            </span>
            <button
              type="button"
              className={styles.addButton}
              disabled={isCartLoading}
              onClick={() => void addItem(item.item_id)}
            >
              Add to Cart
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
