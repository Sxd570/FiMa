import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Modal from "./Modal";
import ui from "./ui.module.css";
import styles from "./AddTransactionDialog.module.css";
import { useApp } from "../store/appProvider";
import { getBudgetDetails } from "../services/budget";
import { createTransaction } from "../services/transaction";
import { apiErrorMessage } from "../utils/apiError";
import { monthLabel, todayISO } from "../utils/format";

/**
 * Records a transaction against one of the month's budgets. The category
 * list is the budgets of the month the date falls in: the API only returns
 * transactions that are linked to a budget, so one without a budget would
 * never show up anywhere.
 */
export default function AddTransactionDialog({ onClose, onSaved }) {
  const { user } = useApp();
  const [kind, setKind] = useState("expense");
  const [amount, setAmount] = useState("");
  const [budgetId, setBudgetId] = useState("");
  const [note, setNote] = useState("");
  const [date, setDate] = useState(todayISO);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const month = (date || todayISO()).slice(0, 7);
  const [budgets, setBudgets] = useState({ month: null, list: [], error: "" });

  useEffect(() => {
    let cancelled = false;
    getBudgetDetails(user.userId, month)
      .then((data) => {
        if (cancelled) return;
        const list = [...(data.budget_details || [])].sort((a, b) => a.budget_name.localeCompare(b.budget_name));
        setBudgets({ month, list, error: "" });
        setBudgetId((current) => (list.some((b) => b.budget_id === current) ? current : list[0]?.budget_id || ""));
      })
      .catch((err) => {
        if (!cancelled) setBudgets({ month, list: [], error: apiErrorMessage(err, "Couldn't load your budgets.") });
      });
    return () => {
      cancelled = true;
    };
  }, [user.userId, month]);

  const loadingBudgets = budgets.month !== month;
  const selected = budgets.list.find((b) => b.budget_id === budgetId);

  const save = async (e) => {
    e.preventDefault();
    const amt = parseFloat(amount);
    if (!(amt > 0)) {
      setError("Enter an amount greater than zero.");
      return;
    }
    if (!date) {
      setError("Pick the date of the transaction.");
      return;
    }
    if (!selected) {
      setError(`Choose a budget for ${monthLabel(month)}.`);
      return;
    }
    setSaving(true);
    setError("");
    try {
      await createTransaction(user.userId, {
        budget_id: selected.budget_id,
        transaction_type: kind,
        transaction_info: note.trim() || selected.budget_name,
        transaction_amount: amt,
        transaction_date: date,
      });
      onSaved();
    } catch (err) {
      setError(apiErrorMessage(err, "Couldn't save the transaction. Please try again."));
      setSaving(false);
    }
  };

  return (
    <Modal title="Add transaction" onClose={onClose}>
      <form className={ui.form} onSubmit={save} noValidate>
        <div className={ui.dialogBody}>
          <div role="group" aria-label="Transaction type" className={styles.typeToggle}>
            <button
              type="button"
              aria-pressed={kind === "expense"}
              className={kind === "expense" ? ui.segmentActive : ui.segment}
              onClick={() => setKind("expense")}
            >
              Expense
            </button>
            <button
              type="button"
              aria-pressed={kind === "income"}
              className={kind === "income" ? `${ui.segmentActive} ${styles.incomeActive}` : ui.segment}
              onClick={() => setKind("income")}
            >
              Income
            </button>
          </div>

          <div className={ui.field}>
            <label htmlFor="addtx-amount" className={ui.label}>
              Amount
            </label>
            <div className={ui.moneyField}>
              <span aria-hidden="true" className={ui.moneySymbol}>
                ₹
              </span>
              <input
                id="addtx-amount"
                type="number"
                inputMode="decimal"
                min="0"
                step="any"
                placeholder="0"
                className={ui.moneyInput}
                value={amount}
                onChange={(e) => {
                  setAmount(e.target.value);
                  setError("");
                }}
              />
            </div>
          </div>

          <div className={ui.field}>
            <span id="addtx-budget" className={ui.label}>
              Budget
            </span>
            {loadingBudgets ? (
              <p className={ui.hint}>Loading budgets for {monthLabel(month)}…</p>
            ) : budgets.error ? (
              <p className={ui.fieldError}>{budgets.error}</p>
            ) : budgets.list.length === 0 ? (
              <p className={ui.hint}>
                There are no budgets for {monthLabel(month)}.{" "}
                <Link to="/budgets" className={ui.link} onClick={onClose}>
                  Create one first
                </Link>
                .
              </p>
            ) : (
              <div role="radiogroup" aria-labelledby="addtx-budget" className={styles.chips}>
                {budgets.list.map((b) => (
                  <button
                    key={b.budget_id}
                    type="button"
                    role="radio"
                    aria-checked={b.budget_id === budgetId}
                    className={b.budget_id === budgetId ? ui.chipSelected : ui.chip}
                    onClick={() => {
                      setBudgetId(b.budget_id);
                      setError("");
                    }}
                  >
                    {b.budget_name}
                  </button>
                ))}
              </div>
            )}
            {kind === "income" && budgets.list.length > 0 && (
              <p className={ui.hint}>Income is listed under this budget but doesn't count toward its spending.</p>
            )}
          </div>

          <div className={ui.fieldRow}>
            <div className={ui.field}>
              <label htmlFor="addtx-note" className={ui.label}>
                Description
              </label>
              <input
                id="addtx-note"
                type="text"
                maxLength={255}
                placeholder={selected ? `e.g. ${selected.budget_name}` : "e.g. Petrol"}
                className={ui.input}
                value={note}
                onChange={(e) => setNote(e.target.value)}
              />
            </div>
            <div className={ui.field}>
              <label htmlFor="addtx-date" className={ui.label}>
                Date
              </label>
              <input
                id="addtx-date"
                type="date"
                className={ui.input}
                value={date}
                onChange={(e) => {
                  setDate(e.target.value);
                  setError("");
                }}
              />
            </div>
          </div>

          {error && (
            <p role="alert" className={ui.formError}>
              {error}
            </p>
          )}
        </div>

        <div className={ui.dialogFooter}>
          <div className={ui.dialogFooterEnd}>
            <button type="button" className={ui.btnSecondary} onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className={ui.btnPrimary} disabled={saving}>
              {saving ? "Saving…" : "Save transaction"}
            </button>
          </div>
        </div>
      </form>
    </Modal>
  );
}
