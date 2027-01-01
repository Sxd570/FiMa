import { useEffect, useState } from "react";
import ConfirmDelete from "../../components/ConfirmDelete";
import Field from "../../components/Field";
import FormModal from "../../components/FormModal";
import Segmented from "../../components/Segmented";
import useSubmit from "../../hooks/useSubmit";
import useBudgets from "./useBudgets";
import ui from "../../components/ui.module.css";
import styles from "./Transaction.module.css";
import { getBudget } from "../../services/budget";
import { createTransaction, deleteTransaction, editTransaction } from "../../services/transaction";
import { remainingText } from "../../utils/budget";
import { formatMoney, monthLabel, todayISO } from "../../utils/format";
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

/** Form for a new transaction, or for changing `transaction`. `save` gets the API's fields. */
function TransactionForm({ transaction, title, submitLabel, save, fallback, onClose, onSaved }) {
  const [type, setType] = useState(transaction?.transaction_type ?? "expense");
  const [date, setDate] = useState(transaction?.transaction_date ?? todayISO);
  const [budgetId, setBudgetId] = useState(transaction?.budget_id ?? "");

  const expense = type === "expense";
  // Budgets belong to a month, so offer the ones for the month of the transaction.
  const month = date.slice(0, 7);
  const monthBudgets = useBudgets(month);
  const remaining = useRemaining(budgetId);
  // The budget it is in now can belong to another month than its date.
  const keepsOtherBudget =
    Boolean(budgetId) &&
    budgetId === transaction?.budget_id &&
    !monthBudgets.budgets.some((b) => b.budget_id === budgetId);

  const handleDate = (e) => {
    const next = e.target.value;
    if (next.slice(0, 7) !== month) setBudgetId("");
    setDate(next);
  };

  const { busy, error, submit } = useSubmit(
    (values) =>
      save({
        budget_id: expense ? budgetId : null,
        transaction_type: type,
        transaction_info: values.info.trim(),
        transaction_amount: Number(values.amount),
        transaction_date: date,
      }),
    onSaved,
    fallback
  );

  return (
    <FormModal
      title={title}
      submitLabel={submitLabel ?? (expense ? "Add expense" : "Add income")}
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
        defaultValue={transaction?.transaction_amount}
        data-autofocus
        controlClassName={styles.amountInput}
      />
      <Field
        label="Description"
        name="info"
        {...NAME_INPUT}
        placeholder={expense ? "e.g. Dinner with friends" : "e.g. Salary, refund"}
        defaultValue={transaction?.transaction_info}
      />
      <Field label="Date" type="date" required value={date} onChange={handleDate} />
      {expense && (
        <Field
          label="Budget"
          required
          value={budgetId}
          onChange={(e) => setBudgetId(e.target.value)}
          hint={keepsOtherBudget && remaining ? remaining : budgetHint({ month, ...monthBudgets }, remaining)}
        >
          <option value="">Choose…</option>
          {keepsOtherBudget && <option value={budgetId}>{transaction.budget_name}</option>}
          {monthBudgets.budgets.map((b) => (
            <option key={b.budget_id} value={b.budget_id}>
              {b.budget_name}
            </option>
          ))}
        </Field>
      )}
      {!expense && transaction?.budget_id && (
        <p className={ui.hint}>It stays in the {transaction.budget_name} budget, but doesn’t count as spent.</p>
      )}
    </FormModal>
  );
}

export function AddTransaction({ onClose, onSaved }) {
  return (
    <TransactionForm
      title="Add transaction"
      save={createTransaction}
      fallback="Couldn’t add the transaction. Please try again."
      onClose={onClose}
      onSaved={onSaved}
    />
  );
}

export function EditTransaction({ transaction, onClose, onSaved }) {
  return (
    <TransactionForm
      transaction={transaction}
      title="Edit transaction"
      submitLabel="Save changes"
      save={(fields) => editTransaction(transaction.transaction_id, fields)}
      fallback="Couldn’t save the transaction. Please try again."
      onClose={onClose}
      onSaved={onSaved}
    />
  );
}

export function DeleteTransaction({ transaction, onClose, onSaved }) {
  const { busy, error, submit } = useSubmit(
    () => deleteTransaction(transaction.transaction_id),
    onSaved,
    "Couldn’t delete the transaction. Please try again."
  );
  const amount = formatMoney(transaction.transaction_amount);
  const expense = transaction.transaction_type === "expense";

  return (
    <ConfirmDelete
      title={`Delete ${transaction.transaction_info}?`}
      text={
        expense && transaction.budget_name
          ? `${amount} will be taken off what you’ve spent in ${transaction.budget_name}. This can’t be undone.`
          : `This ${expense ? "expense" : "income"} of ${amount} will be removed. This can’t be undone.`
      }
      confirmLabel="Delete transaction"
      busy={busy}
      error={error}
      onClose={onClose}
      onConfirm={submit}
    />
  );
}
