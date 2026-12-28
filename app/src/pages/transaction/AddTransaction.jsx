import { useEffect, useState } from "react";
import Field from "../../components/Field";
import FormModal from "../../components/FormModal";
import Segmented from "../../components/Segmented";
import useSubmit from "../../hooks/useSubmit";
import useBudgets from "./useBudgets";
import styles from "./Transaction.module.css";
import { getBudget } from "../../services/budget";
import { createTransaction } from "../../services/transaction";
import { remainingText } from "../../utils/budget";
import { monthLabel, todayISO } from "../../utils/format";
import { AMOUNT_INPUT, NAME_INPUT } from "../../utils/limits";

const TYPES = [
  { value: "expense", label: "Expense" },
  { value: "income", label: "Income" },
];

/** "₹280 left" for the chosen budget, or null until it is known. */
function useRemaining(budgetId) {
  const [budget, setBudget] = useState(null);

  useEffect(() => {
    if (!budgetId) return undefined;
    const controller = new AbortController();
    // Only a hint, so the form works the same without it.
    getBudget(budgetId, { signal: controller.signal }).then(setBudget, () => {});
    return () => controller.abort();
  }, [budgetId]);

  return budget?.budget_id === budgetId ? remainingText(budget) : null;
}

function budgetHint({ month, budgets, loading, failed }, remaining) {
  if (!month) return "Choose a date to see its budgets.";
  if (loading) return "Loading budgets…";
  if (failed) return "Couldn’t load budgets. Close this window and try again.";
  if (budgets.length === 0) return `No budgets for ${monthLabel(month)}. Every expense needs one.`;
  return remaining ?? "Every expense needs a budget.";
}

export default function AddTransaction({ onClose, onAdded }) {
  const [type, setType] = useState("expense");
  const [date, setDate] = useState(todayISO);
  const [budgetId, setBudgetId] = useState("");

  const expense = type === "expense";
  // Budgets belong to a month, so offer the ones for the month of the transaction.
  const month = date.slice(0, 7);
  const monthBudgets = useBudgets(month);
  const remaining = useRemaining(budgetId);

  const handleDate = (e) => {
    const next = e.target.value;
    if (next.slice(0, 7) !== month) setBudgetId("");
    setDate(next);
  };

  const { busy, error, submit } = useSubmit(
    (values) =>
      createTransaction({
        budget_id: expense ? budgetId : null,
        transaction_type: type,
        transaction_info: values.info.trim(),
        transaction_amount: Number(values.amount),
        transaction_date: date,
      }),
    onAdded,
    "Couldn’t add the transaction. Please try again."
  );

  return (
    <FormModal
      title="Add transaction"
      submitLabel={expense ? "Add expense" : "Add income"}
      busy={busy}
      error={error}
      onClose={onClose}
      onSubmit={submit}
    >
      <Segmented label="Type" options={TYPES} value={type} onChange={setType} />
      <Field
        label="Amount (₹)"
        name="amount"
        {...AMOUNT_INPUT}
        placeholder="0"
        data-autofocus
        controlClassName={styles.amountInput}
      />
      <Field
        label="Description"
        name="info"
        {...NAME_INPUT}
        placeholder={expense ? "e.g. Dinner with friends" : "e.g. Salary, refund"}
      />
      <Field label="Date" type="date" required value={date} onChange={handleDate} />
      {expense && (
        <Field
          label="Budget"
          required
          value={budgetId}
          onChange={(e) => setBudgetId(e.target.value)}
          hint={budgetHint({ month, ...monthBudgets }, remaining)}
        >
          <option value="">Choose…</option>
          {monthBudgets.budgets.map((b) => (
            <option key={b.budget_id} value={b.budget_id}>
              {b.budget_name}
            </option>
          ))}
        </Field>
      )}
    </FormModal>
  );
}
