import { useCallback, useEffect, useState } from "react";
import { Plus } from "lucide-react";
import styles from "./Budget.module.css";
import ui from "../../components/ui.module.css";
import Modal from "../../components/Modal";
import MonthPicker from "../../components/MonthPicker";
import { ErrorState, LoadingState } from "../../components/PageState";
import { ProgressBar, STATUS_BAR_COLOR, StatusBadge, budgetStatus } from "../../components/Progress";
import CategoryIcon from "../../utils/CategoryIcon";
import { useApp } from "../../store/appProvider";
import { createBudgetService, deleteBudget, editBudgetLimit, getBudgetDetails, getBudgetOverview } from "../../services/budget";
import { apiErrorMessage } from "../../utils/apiError";
import { daysLeftInMonth, formatMoney, monthLabel } from "../../utils/format";

/** Monthly spending limits for the selected month. */
export default function Budget() {
  const { user, month, setMonth, refreshKey, showToast } = useApp();
  const [state, setState] = useState({ status: "loading", overview: null, budgets: [], error: "" });
  // null, { mode: "new" } or { mode: "edit", budget }
  const [modal, setModal] = useState(null);

  const load = useCallback(async () => {
    setState((s) => ({ ...s, status: s.overview ? "refreshing" : "loading", error: "" }));
    try {
      const [overview, details] = await Promise.all([
        getBudgetOverview(user.userId, month),
        getBudgetDetails(user.userId, month),
      ]);
      const budgets = [...(details.budget_details || [])].sort((a, b) => a.budget_name.localeCompare(b.budget_name));
      setState({ status: "ready", overview, budgets, error: "" });
    } catch (err) {
      setState({ status: "error", overview: null, budgets: [], error: apiErrorMessage(err, "Couldn't load your budgets.") });
    }
  }, [user.userId, month]);

  useEffect(() => {
    load();
  }, [load, refreshKey]);

  const openNew = () => setModal({ mode: "new" });

  const header = (
    <div className={ui.pageHeader}>
      <div className={ui.pageHeading}>
        <h1 className={ui.pageTitle}>Budgets</h1>
        <p className={ui.pageSubtitle}>Monthly spending limits · {monthLabel(month)}</p>
      </div>
      <div className={ui.pageActions}>
        <MonthPicker month={month} onChange={setMonth} />
        <button type="button" className={ui.btnPrimary} onClick={openNew}>
          <Plus size={18} strokeWidth={2.2} aria-hidden="true" />
          Create budget
        </button>
      </div>
    </div>
  );

  let content;
  if (state.status === "loading") {
    content = <LoadingState label="Loading budgets…" />;
  } else if (state.status === "error") {
    content = <ErrorState message={state.error} onRetry={load} />;
  } else if (state.budgets.length === 0) {
    content = (
      <div className={ui.stateDashed}>
        <span className={ui.stateTitle}>No budgets for {monthLabel(month)}</span>
        <span className={ui.stateText}>Set a monthly limit for a category like groceries or fuel.</span>
        <button type="button" className={ui.btnPrimary} onClick={openNew}>
          Create budget
        </button>
      </div>
    );
  } else {
    const { overview, budgets } = state;
    const total = overview.budget_total_budget || 0;
    const spent = overview.budget_total_spent || 0;
    const left = total - spent;
    const daysLeft = daysLeftInMonth(month);
    const usedPct = total ? (spent / total) * 100 : 0;

    content = (
      <>
        <section aria-label="This month" className={`${ui.cardPadded} ${styles.summary}`}>
          <div className={styles.summaryMain}>
            <span className={styles.summaryLabel}>{left < 0 ? "Over your budgets this month" : "Left to spend this month"}</span>
            <div className={styles.summaryValueRow}>
              <span className={left < 0 ? `${styles.summaryValue} ${styles.negative}` : styles.summaryValue}>
                {formatMoney(Math.abs(left))}
              </span>
              <span className={styles.summaryOf}>of {formatMoney(total)}</span>
            </div>
            <ProgressBar
              large
              pct={usedPct}
              color={left < 0 ? "var(--danger-bar)" : "var(--primary)"}
              label={`${Math.round(usedPct)}% of total budget used`}
            />
          </div>
          <div className={styles.summaryStats}>
            <div className={styles.stat}>
              <span className={styles.statLabel}>Spent</span>
              <span className={styles.statValue}>{formatMoney(spent)}</span>
            </div>
            <div className={styles.stat}>
              <span className={styles.statLabel}>Safe per day</span>
              <span className={styles.statValue}>{daysLeft > 0 && left > 0 ? formatMoney(left / daysLeft) : "—"}</span>
            </div>
            <div className={styles.stat}>
              <span className={styles.statLabel}>Days left</span>
              <span className={styles.statValue}>{daysLeft}</span>
            </div>
          </div>
        </section>

        <section aria-label="Budgets by category" className={styles.grid}>
          {budgets.map((b) => {
            const status = budgetStatus(b);
            const pct = b.budget_percentage_spent || 0;
            const remaining = b.budget_allocated_amount - b.budget_spent_amount;
            return (
              <article key={b.budget_id} className={`${ui.cardPadded} ${styles.budgetCard}`}>
                <div className={styles.cardTop}>
                  <span className={ui.categoryIconLarge}>
                    <CategoryIcon name={b.budget_name} size={22} />
                  </span>
                  <div className={styles.cardTitleWrap}>
                    <h2 className={styles.cardTitle}>{b.budget_name}</h2>
                    <span className={styles.cardSub}>Limit {formatMoney(b.budget_allocated_amount)} a month</span>
                  </div>
                  <StatusBadge status={status} />
                </div>

                <div className={styles.cardProgress}>
                  <div className={styles.cardAmounts}>
                    <span className={styles.cardSpent}>{formatMoney(b.budget_spent_amount)}</span>
                    <span className={styles.cardPct}>spent · {Math.round(pct)}%</span>
                  </div>
                  <ProgressBar large pct={pct} color={STATUS_BAR_COLOR[status]} label={`${b.budget_name}: ${Math.round(pct)}% of limit used`} />
                </div>

                <div className={styles.cardFooter}>
                  {remaining < 0 ? (
                    <span className={styles.overText}>{formatMoney(-remaining)} over the limit</span>
                  ) : (
                    <span className={styles.leftText}>
                      {formatMoney(remaining)} left
                      {daysLeft > 0 && remaining > 0 ? ` · ${formatMoney(remaining / daysLeft)} a day` : ""}
                    </span>
                  )}
                  <button
                    type="button"
                    className={`${ui.btnSecondary} ${ui.btnSmall}`}
                    aria-label={`Edit ${b.budget_name} budget`}
                    onClick={() => setModal({ mode: "edit", budget: b })}
                  >
                    Edit
                  </button>
                </div>
              </article>
            );
          })}
        </section>
      </>
    );
  }

  return (
    <div className={ui.page}>
      {header}
      {content}
      {modal && (
        <BudgetDialog
          key={modal.mode === "edit" ? modal.budget.budget_id : "new"}
          mode={modal.mode}
          budget={modal.budget}
          month={month}
          existingNames={state.budgets.map((b) => b.budget_name.toLowerCase())}
          userId={user.userId}
          onClose={() => setModal(null)}
          onDone={(message) => {
            setModal(null);
            showToast(message);
            load();
          }}
        />
      )}
    </div>
  );
}

function BudgetDialog({ mode, budget, month, existingNames, userId, onClose, onDone }) {
  const isEdit = mode === "edit";
  const [name, setName] = useState(isEdit ? budget.budget_name : "");
  const [limit, setLimit] = useState(isEdit ? String(budget.budget_allocated_amount) : "");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const save = async (e) => {
    e.preventDefault();
    const trimmed = name.trim();
    const value = parseFloat(limit);
    if (!isEdit) {
      if (!trimmed) return setError("Give the budget a category name.");
      if (existingNames.includes(trimmed.toLowerCase())) {
        return setError(`You already have a budget called ${trimmed} in ${monthLabel(month)}.`);
      }
    }
    if (!(value > 0)) return setError("Enter a monthly limit greater than ₹0.");

    setBusy(true);
    setError("");
    try {
      if (isEdit) {
        await editBudgetLimit(userId, budget.budget_id, value);
        onDone(`${budget.budget_name} limit updated`);
      } else {
        await createBudgetService(userId, { budget_name: trimmed, budget_month: month, budget_limit: value });
        onDone("Budget created");
      }
    } catch (err) {
      setError(apiErrorMessage(err, isEdit ? "Couldn't save the new limit." : "Couldn't create the budget. Please try again."));
      setBusy(false);
    }
  };

  const remove = async () => {
    setBusy(true);
    setError("");
    try {
      await deleteBudget(userId, budget.budget_id);
      onDone(`${budget.budget_name} budget deleted`);
    } catch (err) {
      // The database refuses (500) to delete a budget that transactions still point at.
      setError(
        err?.response?.status >= 500
          ? `Couldn't delete ${budget.budget_name}. A budget that has transactions recorded against it can't be deleted.`
          : apiErrorMessage(err, `Couldn't delete ${budget.budget_name}.`)
      );
      setBusy(false);
    }
  };

  return (
    <Modal title={isEdit ? "Edit budget" : "Create budget"} onClose={onClose}>
      <form className={ui.form} onSubmit={save} noValidate>
        <div className={ui.dialogBody}>
          <div className={ui.field}>
            <label htmlFor="bud-name" className={ui.label}>
              Category
            </label>
            <input
              id="bud-name"
              type="text"
              maxLength={255}
              placeholder="e.g. Subscriptions"
              className={ui.input}
              value={name}
              disabled={isEdit}
              aria-describedby={isEdit ? "bud-name-hint" : undefined}
              onChange={(e) => {
                setName(e.target.value);
                setError("");
              }}
            />
            {isEdit && (
              <p id="bud-name-hint" className={ui.hint}>
                A budget's name can't be changed.
              </p>
            )}
          </div>

          <div className={ui.field}>
            <label htmlFor="bud-limit" className={ui.label}>
              Monthly limit
            </label>
            <div className={ui.moneyField}>
              <span aria-hidden="true" className={ui.moneySymbol}>
                ₹
              </span>
              <input
                id="bud-limit"
                type="number"
                inputMode="decimal"
                min="0"
                step="any"
                placeholder="0"
                className={ui.moneyInput}
                value={limit}
                onChange={(e) => {
                  setLimit(e.target.value);
                  setError("");
                }}
              />
            </div>
          </div>

          <p className={ui.hint}>
            {isEdit
              ? `${formatMoney(budget.budget_spent_amount)} already spent on ${budget.budget_name} in ${monthLabel(month)}.`
              : `The budget applies to ${monthLabel(month)}.`}
          </p>

          {error && (
            <p role="alert" className={ui.formError}>
              {error}
            </p>
          )}
        </div>

        <div className={ui.dialogFooter}>
          {isEdit && (
            <button type="button" className={ui.btnDanger} onClick={remove} disabled={busy}>
              Delete budget
            </button>
          )}
          <div className={ui.dialogFooterEnd}>
            <button type="button" className={ui.btnSecondary} onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className={ui.btnPrimary} disabled={busy}>
              {busy ? "Saving…" : isEdit ? "Save changes" : "Create budget"}
            </button>
          </div>
        </div>
      </form>
    </Modal>
  );
}
