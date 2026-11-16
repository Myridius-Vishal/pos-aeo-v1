import type { Bill } from "../api/types";
import styles from "./BillSummaryCard.module.css";

function formatCurrency(amount: number): string {
  return amount.toFixed(2);
}

interface BillSummaryCardProps {
  readonly bill: Bill;
}

export function BillSummaryCard({ bill }: BillSummaryCardProps): JSX.Element {
  return (
    <section className={styles.card} aria-label="Bill summary">
      <div className={styles.headerRow}>
        <span className={styles.billNumber}>Bill #{bill.bill_number}</span>
        <span className={styles.statusBadge}>
          <span className={styles.statusDot} aria-hidden="true" />
          Paid
        </span>
      </div>
      <p className={styles.dateTime}>{bill.date_time}</p>
      <table className={styles.table}>
        <thead>
          <tr>
            <th scope="col">Item</th>
            <th scope="col">Qty</th>
            <th scope="col">Price</th>
            <th scope="col">Line Total</th>
          </tr>
        </thead>
        <tbody>
          {bill.items.map((item) => (
            <tr key={item.item_id}>
              <td>{item.name}</td>
              <td>{item.quantity}</td>
              <td>{formatCurrency(item.price)}</td>
              <td>{formatCurrency(item.line_total)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className={styles.summaryRow}>
        <span>Grand total</span>
        <span className={styles.grandTotal}>{formatCurrency(bill.grand_total)}</span>
      </div>
    </section>
  );
}
