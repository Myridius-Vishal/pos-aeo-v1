import { useLocation, useNavigate, useParams } from "react-router-dom";
import { BillSummaryCard } from "../components/BillSummaryCard";
import { BillSchema } from "../api/types";
import styles from "./ConfirmationScreen.module.css";

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

export function ConfirmationScreen(): JSX.Element {
  const location = useLocation();
  const navigate = useNavigate();
  const { bill_number: billNumberParam } = useParams<{ bill_number: string }>();

  const locationState: unknown = location.state;
  const rawBill = isRecord(locationState) ? locationState.bill : undefined;
  const parsedBill = BillSchema.safeParse(rawBill);
  const bill = parsedBill.success && String(parsedBill.data.bill_number) === billNumberParam ? parsedBill.data : undefined;

  if (bill === undefined) {
    return (
      <main className={styles.layout}>
        <h1>No confirmed bill to display</h1>
        <p>Return to Checkout to start a new sale.</p>
        <button type="button" className={styles.backButton} onClick={() => navigate("/")}>
          Back to Checkout
        </button>
      </main>
    );
  }

  return (
    <main className={styles.layout}>
      <h1>Payment Confirmed</h1>
      <BillSummaryCard bill={bill} />
      <button type="button" className={styles.backButton} onClick={() => navigate("/")}>
        Start New Sale
      </button>
    </main>
  );
}
