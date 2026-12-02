import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Search } from "lucide-react";
import styles from "./Transaction.module.css";
import ui from "../../components/ui.module.css";
import MonthPicker from "../../components/MonthPicker";
import { ErrorState, LoadingState } from "../../components/PageState";
import CategoryIcon from "../../utils/CategoryIcon";
import { useApp } from "../../store/appProvider";
import { getTransactions } from "../../services/transaction";
import { apiErrorMessage } from "../../utils/apiError";
import { dayHeading, formatMoney, formatSigned, monthLabel, monthRange } from "../../utils/format";

const TYPES = [
  { value: "all", label: "All" },
  { value: "expense", label: "Expenses" },
  { value: "income", label: "Income" },
];

// Enough for a month of personal transactions; the API has no upper cap on limit.
const MONTH_LIMIT = 1000;

/**
 * Every transaction in the selected month, newest first, grouped by day.
 * The header search box (?q=) and the type and category filters work on the
 * loaded month. Editing and deleting aren't offered: those API endpoints
 * aren't implemented yet.
 */
export default function Transaction() {
  const { user, month, setMonth, refreshKey } = useApp();
  const [searchParams, setSearchParams] = useSearchParams();
  const query = (searchParams.get("q") || "").trim().toLowerCase();
  const [type, setType] = useState("all");
  const [category, setCategory] = useState("all");
  const [state, setState] = useState({ status: "loading", items: [], error: "" });

  const load = useCallback(async () => {
    setState((s) => ({ ...s, status: s.items.length ? "refreshing" : "loading", error: "" }));
    try {
      const data = await getTransactions(user.userId, { ...monthRange(month), limit: MONTH_LIMIT });
      setState({ status: "ready", items: data.transactions || [], error: "" });
    } catch (err) {
      setState({ status: "error", items: [], error: apiErrorMessage(err, "Couldn't load your transactions.") });
    }
  }, [user.userId, month]);

  useEffect(() => {
    load();
  }, [load, refreshKey]);

  const categories = useMemo(
    () => [...new Set(state.items.map((t) => t.budget_name))].sort((a, b) => a.localeCompare(b)),
    [state.items]
  );

  // A category from another month may not exist in this one.
  const activeCategory = category !== "all" && !categories.includes(category) ? "all" : category;

  const shown = useMemo(
    () =>
      state.items.filter(
        (t) =>
          (type === "all" || t.transaction_type === type) &&
          (activeCategory === "all" || t.budget_name === activeCategory) &&
          (!query ||
            t.transaction_info.toLowerCase().includes(query) ||
            t.budget_name.toLowerCase().includes(query))
      ),
    [state.items, type, activeCategory, query]
  );

  const groups = useMemo(() => {
    const byDate = new Map();
    shown.forEach((t) => {
      if (!byDate.has(t.transaction_date)) byDate.set(t.transaction_date, []);
      byDate.get(t.transaction_date).push(t);
    });
    return [...byDate.entries()]
      .sort(([a], [b]) => (a < b ? 1 : -1))
      .map(([date, rows]) => ({
        date,
        rows,
        net: rows.reduce((sum, t) => sum + (t.transaction_type === "income" ? t.transaction_amount : -t.transaction_amount), 0),
      }));
  }, [shown]);

  let spent = 0;
  let received = 0;
  shown.forEach((t) => {
    if (t.transaction_type === "income") received += t.transaction_amount;
    else spent += t.transaction_amount;
  });

  const filtered = type !== "all" || activeCategory !== "all" || !!query;
  const clearFilters = () => {
    setType("all");
    setCategory("all");
    setSearchParams({}, { replace: true });
  };

  let body;
  if (state.status === "loading") {
    body = <LoadingState label="Loading transactions…" />;
  } else if (state.status === "error") {
    body = <ErrorState message={state.error} onRetry={load} />;
  } else if (state.items.length === 0) {
    body = (
      <div className={ui.state}>
        <span className={ui.stateTitle}>No transactions in {monthLabel(month)}</span>
        <span className={ui.stateText}>Use Add transaction to record one, or pick another month.</span>
      </div>
    );
  } else if (groups.length === 0) {
    body = (
      <div className={ui.state}>
        <span className={ui.stateIcon}>
          <Search size={22} aria-hidden="true" />
        </span>
        <span className={ui.stateTitle}>No transactions found</span>
        <span className={ui.stateText}>Try a different search or clear the filters.</span>
        <button type="button" className={ui.btnSecondary} onClick={clearFilters}>
          Clear filters
        </button>
      </div>
    );
  } else {
    body = groups.map((group) => (
      <div key={group.date}>
        <div className={styles.dayHeader}>
          <span>{dayHeading(group.date)}</span>
          <span className="tabular">{formatSigned(group.net, group.net >= 0)}</span>
        </div>
        {group.rows.map((t) => {
          const isIncome = t.transaction_type === "income";
          return (
            <div key={t.transaction_id} className={styles.row}>
              <span className={ui.categoryIcon}>
                <CategoryIcon name={t.budget_name} />
              </span>
              <div className={styles.rowText}>
                <span className={styles.note}>{t.transaction_info}</span>
                <span className={styles.meta}>{t.budget_name}</span>
              </div>
              <span className={`${isIncome ? ui.amountIncome : ui.amountExpense} ${styles.amount}`}>
                {formatSigned(t.transaction_amount, isIncome)}
              </span>
            </div>
          );
        })}
      </div>
    ));
  }

  return (
    <div className={ui.page}>
      <div className={ui.pageHeader}>
        <div className={ui.pageHeading}>
          <h1 className={ui.pageTitle}>Transactions</h1>
          <p className={ui.pageSubtitle}>Every rupee in and out, newest first.</p>
        </div>
        {state.status !== "loading" && state.status !== "error" && (
          <p className={styles.summary}>
            {shown.length} {shown.length === 1 ? "transaction" : "transactions"} · {formatMoney(spent)} spent ·{" "}
            {formatMoney(received)} received
          </p>
        )}
      </div>

      <section aria-label="Filters" className={styles.filters}>
        <div role="group" aria-label="Type" className={ui.segmentedOnSurface}>
          {TYPES.map((t) => (
            <button
              key={t.value}
              type="button"
              aria-pressed={type === t.value}
              className={type === t.value ? ui.segmentActive : ui.segment}
              onClick={() => setType(t.value)}
            >
              {t.label}
            </button>
          ))}
        </div>

        <label htmlFor="cat-filter" className="visually-hidden">
          Category
        </label>
        <select
          id="cat-filter"
          className={`${ui.select} ${styles.categorySelect}`}
          value={activeCategory}
          onChange={(e) => setCategory(e.target.value)}
        >
          <option value="all">All categories</option>
          {categories.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>

        <MonthPicker month={month} onChange={setMonth} />

        {filtered && (
          <button type="button" className={ui.btnGhost} onClick={clearFilters}>
            Clear filters
          </button>
        )}
      </section>

      <section aria-label="Transaction list" className={`${ui.card} ${styles.list}`}>
        {body}
      </section>
    </div>
  );
}
