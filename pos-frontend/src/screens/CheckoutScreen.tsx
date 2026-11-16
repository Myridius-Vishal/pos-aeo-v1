import { CartPanel } from "../components/CartPanel";
import { CatalogueGrid } from "../components/CatalogueGrid";
import styles from "./CheckoutScreen.module.css";

export function CheckoutScreen(): JSX.Element {
  return (
    <div className={styles.layout}>
      <header className={styles.header}>
        <h1>Stationery POS</h1>
      </header>
      <CatalogueGrid />
      <CartPanel />
    </div>
  );
}
