import { useLayoutEffect, useRef, useState } from "react";
import Chip from "../../components/Chip";
import Field from "../../components/Field";
import Icon from "../../components/Icon";
import LoadError from "../../components/LoadError";
import LoadMoreTrigger from "../../components/LoadMoreTrigger";
import PageHeader from "../../components/PageHeader";
import { AddTransaction, DeleteTransaction, EditTransaction } from "./TransactionDialogs";
import useBudgets from "./useBudgets";
import useTransactions from "./useTransactions";
import ui from "../../components/ui.module.css";
import styles from "./Transaction.module.css";
import { formatMoney, fullDate, monthLabel, monthRange, shiftMonth, todayISO } from "../../utils/format";

const NO_FILTERS = { from: "", to: "", budget: "", type: "" };
const MAX_BUDGET_MONTHS = 12;

/**
 * Months whose budgets the filter offers, newest first and joined with commas:
 * the ones in the date range, up to a year back from its end.
 */
function budgetMonths({ from, to }) {
  const first = from.slice(0, 7);
  let month = (to || (from > todayISO() ? from : todayISO())).slice(0, 7);
  const months = [month];
  while (first && month > first && months.length < MAX_BUDGET_MONTHS) {
    month = shiftMonth(month, -1);
    months.push(month);
  }
  return months.join(",");
}

function Row({ transaction: t, onEdit, onDelete }) {
  const income = t.transaction_type === "income";

  return (
    <tr>
      <td className={styles.date}>{fullDate(t.transaction_date)}</td>
      <td className={styles.info} title={t.transaction_info}>
        {t.transaction_info}
      </td>
      <td className={styles.budget} title={t.budget_name ?? undefined}>
        {t.budget_name ? <Chip>{t.budget_name}</Chip> : <span className={styles.none}>—</span>}
      </td>
      <td>
        <Chip tone={income ? "ok" : "neutral"}>{income ? "Income" : "Expense"}</Chip>
      </td>
      <td className={income ? `${styles.amount} ${styles.income}` : styles.amount}>
        {income && "+"}
        {formatMoney(t.transaction_amount)}
      </td>
      <td>
        <div className={styles.actions}>
          <button
            type="button"
            title="Edit"
            aria-label={`Edit ${t.transaction_info}`}
            className={ui.cardMenuButton}
            onClick={() => onEdit(t)}
          >
            <Icon name="edit" size={16} />
          </button>
          <button
            type="button"
            title="Delete"
            aria-label={`Delete ${t.transaction_info}`}
            className={ui.cardMenuButton}
            onClick={() => onDelete(t)}
          >
            <Icon name="trash" size={16} />
          </button>
        </div>
      </td>
    </tr>
  );
}

/** Scrolls inside the card, under a fixed heading row. `children` goes after the last row. */
function Table({ transactions, page, reloading, onEdit, onDelete, children }) {
  const scrollRef = useRef(null);

  // A new first page is a new list, so start it from the top.
  useLayoutEffect(() => {
    if (page === 1) scrollRef.current.scrollTop = 0;
  }, [transactions, page]);

  return (
    <div
      ref={scrollRef}
      role="region"
      aria-label="Transaction list"
      tabIndex={0}
      aria-busy={reloading}
      className={styles.scroll}
    >
      <div className={styles.rows}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th scope="col">Date</th>
              <th scope="col">Description</th>
              <th scope="col">Budget</th>
              <th scope="col">Type</th>
              <th scope="col">Amount</th>
              <th scope="col" aria-label="Actions" />
            </tr>
          </thead>
          <tbody>
            {transactions.map((t) => (
              <Row key={t.transaction_id} transaction={t} onEdit={onEdit} onDelete={onDelete} />
            ))}
          </tbody>
        </table>
        {children}
      </div>
    </div>
  );
}

function Empty({ loading }) {
  return (
    <div className={styles.empty}>
      {loading ? (
        <span>Loading transactions…</span>
      ) : (
        <>
          <strong>No transactions found</strong>
          <span>Try a wider date range, or clear the filters.</span>
        </>
      )}
    </div>
  );
}

export default function Transaction() {
  const [filters, setFilters] = useState(() => ({ ...NO_FILTERS, ...monthRange(todayISO().slice(0, 7)) }));
  // { type: "new" | "edit" | "delete", transaction }
  const [dialog, setDialog] = useState(null);

  const { transactions, page, hasMore, loading, loadingMore, error, loadMore, retry, reload } = useTransactions(filters);
  const months = budgetMonths(filters);
  const { budgets, failed: budgetsFailed } = useBudgets(months);
  const count = transactions.length;

  const filterProps = (name) => ({
    value: filters[name],
    onChange: (e) => {
      const next = { ...filters, [name]: e.target.value };
      // The chosen budget may not be offered for the new dates.
      if (budgetMonths(next) !== months) next.budget = "";
      setFilters(next);
    },
  });

  const closeDialog = () => setDialog(null);
  const handleSaved = () => {
    closeDialog();
    reload();
  };
  const dialogProps = { onClose: closeDialog, onSaved: handleSaved };

  return (
    <>
      <PageHeader title="Transactions" subtitle="Every rupee in and out, newest first.">
        <button type="button" className={`${ui.button} ${ui.buttonLarge}`} onClick={() => setDialog({ type: "new" })}>
          <Icon name="plus" strokeWidth={2.2} />
          Add transaction
        </button>
      </PageHeader>

      <div role="group" aria-label="Filters" className={`${ui.card} ${styles.filters}`}>
        <Field label="From" type="date" max={filters.to || undefined} {...filterProps("from")} />
        <Field label="To" type="date" min={filters.from || undefined} {...filterProps("to")} />
        <Field label="Budget" {...filterProps("budget")}>
          <option value="">{budgetsFailed ? "Couldn’t load budgets" : "All budgets"}</option>
          {budgets.map((b) => (
            <option key={b.budget_id} value={b.budget_id}>
              {months.includes(",") ? `${b.budget_name} · ${monthLabel(b.month)}` : b.budget_name}
            </option>
          ))}
        </Field>
        <Field label="Type" {...filterProps("type")}>
          <option value="">All types</option>
          <option value="income">Income</option>
          <option value="expense">Expense</option>
        </Field>
        <button type="button" className={ui.buttonGhost} onClick={() => setFilters(NO_FILTERS)}>
          Clear
        </button>
      </div>

      <section aria-label="Transactions" className={`${ui.card} ${styles.list}`}>
        {count > 0 && (
          <Table
            transactions={transactions}
            page={page}
            reloading={loading && !loadingMore}
            onEdit={(transaction) => setDialog({ type: "edit", transaction })}
            onDelete={(transaction) => setDialog({ type: "delete", transaction })}
          >
            {hasMore && !loading && !error && <LoadMoreTrigger onReach={loadMore} />}
          </Table>
        )}
        {count === 0 && !error && <Empty loading={loading} />}
        {error && (
          <div className={styles.problem}>
            <LoadError message={error} onRetry={retry} />
          </div>
        )}
        {count > 0 && !error && (
          <div className={styles.footer}>
            <span aria-live="polite">
              Showing {count} {count === 1 ? "transaction" : "transactions"}
            </span>
            {loadingMore && <span>Loading more…</span>}
          </div>
        )}
      </section>

      {dialog?.type === "new" && <AddTransaction {...dialogProps} />}
      {dialog?.type === "edit" && <EditTransaction transaction={dialog.transaction} {...dialogProps} />}
      {dialog?.type === "delete" && <DeleteTransaction transaction={dialog.transaction} {...dialogProps} />}
    </>
  );
}
