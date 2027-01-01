import styles from "./Dashboard.module.css";
import { formatMoney, shortDate } from "../../utils/format";
import { budgetLabel } from "./report";

/** List row with a colour dot. Pass a `transaction`, or the texts to show. */
export default function TransactionLine({ transaction, hideDate = false, color, name, note, amount }) {
  const income = transaction?.transaction_type === "income";
  if (transaction) {
    const source = income ? "Income" : budgetLabel(transaction.budget_name);
    name = transaction.transaction_info;
    note = hideDate ? source : `${source} · ${shortDate(transaction.transaction_date)}`;
    amount = `${income ? "+" : ""}${formatMoney(transaction.transaction_amount)}`;
  }

  return (
    <li className={styles.line}>
      <span className={styles.dot} style={{ background: income ? "var(--accent-text)" : color }} />
      <div>
        <span className={styles.lineName}>{name}</span>
        <span className={styles.lineNote}>{note}</span>
      </div>
      <span className={income ? `${styles.amount} ${styles.income}` : styles.amount}>{amount}</span>
    </li>
  );
}
