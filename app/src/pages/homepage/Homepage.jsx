import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import styles from "./Homepage.module.css";
import ui from "../../components/ui.module.css";
import MonthPicker from "../../components/MonthPicker";
import { ErrorState, LoadingState } from "../../components/PageState";
import { ProgressBar, STATUS_BAR_COLOR, StatusBadge, budgetStatus } from "../../components/Progress";
import CategoryIcon from "../../utils/CategoryIcon";
import { useApp } from "../../store/appProvider";
import { getBudgetDetails, getBudgetOverview } from "../../services/budget";
import { getTransactions } from "../../services/transaction";
import { getGoals, getGoalsOverview } from "../../services/goal";
import { apiErrorMessage } from "../../utils/apiError";
import { daysLeftInMonth, formatMoney, formatSigned, greeting, monthLabel, monthRange, shortDate } from "../../utils/format";

/** Overview: the selected month's budgets and spending, recent transactions and goal progress. */
export default function Homepage() {
  const { user, month, setMonth, refreshKey } = useApp();
  const [state, setState] = useState({ status: "loading", data: null, error: "" });
  const [hovered, setHovered] = useState(null);

  const load = useCallback(async () => {
    setState((s) => ({ ...s, status: s.data ? "refreshing" : "loading", error: "" }));
    try {
      const [overview, details, recent, goalsOverview, goals] = await Promise.all([
        getBudgetOverview(user.userId, month),
        getBudgetDetails(user.userId, month),
        getTransactions(user.userId, { ...monthRange(month), limit: 5 }),
        getGoalsOverview(user.userId),
        getGoals(user.userId),
      ]);
      setState({
        status: "ready",
        error: "",
        data: {
          overview,
          budgets: details.budget_details || [],
          recent: recent.transactions || [],
          goalsOverview,
          goals: goals.goal_details || [],
        },
      });
    } catch (err) {
      setState({ status: "error", data: null, error: apiErrorMessage(err, "Couldn't load your overview.") });
    }
  }, [user.userId, month]);

  useEffect(() => {
    load();
  }, [load, refreshKey]);

  const header = (
    <div className={ui.pageHeader}>
      <div className={ui.pageHeading}>
        <h1 className={ui.pageTitle}>
          {greeting()}, {user.name}
        </h1>
        <p className={ui.pageSubtitle}>Here's your money in {monthLabel(month)}.</p>
      </div>
      <MonthPicker month={month} onChange={setMonth} />
    </div>
  );

  if (state.status === "loading") {
    return (
      <div className={ui.page}>
        {header}
        <LoadingState label="Loading your overview…" />
      </div>
    );
  }
  if (state.status === "error") {
    return (
      <div className={ui.page}>
        {header}
        <ErrorState message={state.error} onRetry={load} />
      </div>
    );
  }

  const { overview, budgets, recent, goalsOverview, goals } = state.data;
  const totalBudget = overview.budget_total_budget || 0;
  const totalSpent = overview.budget_total_spent || 0;
  const remaining = totalBudget - totalSpent;
  const daysLeft = daysLeftInMonth(month);

  let leftHint;
  if (!budgets.length) leftHint = "No budgets set for this month";
  else if (remaining < 0) leftHint = `${formatMoney(-remaining)} over your budgets`;
  else if (daysLeft > 0) leftHint = `About ${formatMoney(remaining / daysLeft)} a day for ${daysLeft} ${daysLeft === 1 ? "day" : "days"}`;
  else leftHint = "This month has ended";

  // Spending by category: the month's budgets, biggest spend first.
  const spending = budgets.filter((b) => b.budget_spent_amount > 0).sort((a, b) => b.budget_spent_amount - a.budget_spent_amount);
  const maxSpend = spending[0]?.budget_spent_amount || 1;

  // Budgets to watch: over the limit first, then near it.
  const watch = budgets
    .filter((b) => budgetStatus(b) !== "ok")
    .sort((a, b) => (b.budget_percentage_spent || 0) - (a.budget_percentage_spent || 0))
    .slice(0, 4);

  const topGoals = [...goals].sort((a, b) => (b.goal_percentage || 0) - (a.goal_percentage || 0)).slice(0, 3);

  return (
    <div className={ui.page}>
      {header}

      <section aria-label="Key figures" className={styles.figures}>
        <div className={styles.figure}>
          <span className={styles.figureLabel}>Budgeted</span>
          <span className={styles.figureValue}>{formatMoney(totalBudget)}</span>
          <span className={styles.figureHint}>
            {budgets.length} {budgets.length === 1 ? "budget" : "budgets"} this month
          </span>
        </div>
        <div className={styles.figure}>
          <span className={styles.figureLabel}>Spent</span>
          <span className={styles.figureValue}>{formatMoney(totalSpent)}</span>
          <span className={styles.figureHint}>
            {totalBudget ? `${Math.round((totalSpent / totalBudget) * 100)}% of your budgets` : "Nothing budgeted yet"}
          </span>
        </div>
        <div className={styles.figure}>
          <span className={styles.figureLabel}>Left to spend</span>
          <span className={remaining < 0 ? `${styles.figureValue} ${styles.negative}` : `${styles.figureValue} ${styles.positive}`}>
            {remaining < 0 ? `−${formatMoney(-remaining)}` : formatMoney(remaining)}
          </span>
          <span className={styles.figureHint}>{leftHint}</span>
        </div>
        <div className={styles.figure}>
          <span className={styles.figureLabel}>Saved to goals</span>
          <span className={styles.figureValue}>{formatMoney(goalsOverview.total_amount_saved)}</span>
          <span className={styles.figureHint}>
            Across {goalsOverview.total_goals_count} {goalsOverview.total_goals_count === 1 ? "goal" : "goals"}
          </span>
        </div>
      </section>

      <div className={styles.row}>
        <section aria-labelledby="cat-title" className={`${ui.cardPadded} ${styles.wide}`}>
          <div className={ui.sectionHeader}>
            <h2 id="cat-title" className={ui.sectionTitle}>
              Spending by category
            </h2>
            <Link to="/transactions" className={ui.link}>
              View transactions
            </Link>
          </div>
          {spending.length === 0 ? (
            <p className={ui.inlineEmpty}>No spending recorded in {monthLabel(month)}.</p>
          ) : (
            <div className={styles.catList}>
              {spending.map((b) => (
                <div
                  key={b.budget_id}
                  className={styles.catRow}
                  onMouseEnter={() => setHovered(b.budget_id)}
                  onMouseLeave={() => setHovered(null)}
                >
                  <span className={styles.catName}>{b.budget_name}</span>
                  <div className={styles.catBarWrap}>
                    <div
                      className={styles.catBar}
                      style={{
                        width: `${Math.max(1, Math.round((b.budget_spent_amount / maxSpend) * 100))}%`,
                        background: hovered === b.budget_id ? "var(--primary-hover)" : "var(--primary)",
                      }}
                    />
                  </div>
                  <span className={styles.catAmount}>{formatMoney(b.budget_spent_amount)}</span>
                  {hovered === b.budget_id && (
                    <div role="tooltip" className={styles.tooltip}>
                      {b.budget_name} · {formatMoney(b.budget_spent_amount)} ·{" "}
                      {Math.round((b.budget_spent_amount / (totalSpent || 1)) * 100)}% of spending
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>

        <section aria-labelledby="watch-title" className={`${ui.cardPadded} ${styles.narrow}`}>
          <div className={ui.sectionHeader}>
            <h2 id="watch-title" className={ui.sectionTitle}>
              Budgets to watch
            </h2>
            <Link to="/budgets" className={ui.link}>
              All budgets
            </Link>
          </div>
          {watch.length === 0 ? (
            <p className={ui.inlineEmpty}>
              {budgets.length ? "Every budget is on track." : `No budgets set for ${monthLabel(month)}.`}
            </p>
          ) : (
            <div className={styles.watchList}>
              {watch.map((b) => {
                const status = budgetStatus(b);
                const pct = b.budget_percentage_spent || 0;
                const left = b.budget_allocated_amount - b.budget_spent_amount;
                return (
                  <div key={b.budget_id} className={styles.watchItem}>
                    <div className={styles.watchTop}>
                      <span className={styles.watchName}>{b.budget_name}</span>
                      <StatusBadge status={status} overLabel="Over" />
                    </div>
                    <ProgressBar pct={pct} color={STATUS_BAR_COLOR[status]} label={`${b.budget_name}: ${Math.round(pct)}% used`} />
                    <span className={styles.watchText}>
                      {formatMoney(b.budget_spent_amount)} of {formatMoney(b.budget_allocated_amount)} ·{" "}
                      {left < 0 ? `${formatMoney(-left)} over` : `${formatMoney(left)} left`}
                    </span>
                  </div>
                );
              })}
            </div>
          )}
        </section>
      </div>

      <div className={styles.row}>
        <section aria-labelledby="recent-title" className={`${ui.card} ${styles.wide} ${styles.recent}`}>
          <div className={`${ui.sectionHeader} ${styles.recentHeader}`}>
            <h2 id="recent-title" className={ui.sectionTitle}>
              Recent transactions
            </h2>
            <Link to="/transactions" className={ui.link}>
              View all
            </Link>
          </div>
          {recent.length === 0 ? (
            <p className={`${ui.inlineEmpty} ${styles.recentEmpty}`}>No transactions in {monthLabel(month)} yet.</p>
          ) : (
            <div>
              {recent.map((t) => {
                const isIncome = t.transaction_type === "income";
                return (
                  <div key={t.transaction_id} className={styles.txRow}>
                    <span className={ui.categoryIcon}>
                      <CategoryIcon name={t.budget_name} />
                    </span>
                    <div className={styles.txText}>
                      <span className={styles.txNote}>{t.transaction_info}</span>
                      <span className={styles.txMeta}>
                        {t.budget_name} · {shortDate(t.transaction_date)}
                      </span>
                    </div>
                    <span className={isIncome ? ui.amountIncome : ui.amountExpense}>
                      {formatSigned(t.transaction_amount, isIncome)}
                    </span>
                  </div>
                );
              })}
            </div>
          )}
        </section>

        <section aria-labelledby="goals-title" className={`${ui.cardPadded} ${styles.narrow}`}>
          <div className={ui.sectionHeader}>
            <h2 id="goals-title" className={ui.sectionTitle}>
              Goals
            </h2>
            <Link to="/goals" className={ui.link}>
              All goals
            </Link>
          </div>
          {topGoals.length === 0 ? (
            <p className={ui.inlineEmpty}>No goals yet.</p>
          ) : (
            <div className={styles.goalList}>
              {topGoals.map((g) => {
                const pct = Math.round(g.goal_percentage || 0);
                return (
                  <div key={g.goal_id} className={styles.goalItem}>
                    <div className={styles.goalTop}>
                      <span className={styles.goalName}>{g.goal_name}</span>
                      <span className={styles.goalPct}>{pct}%</span>
                    </div>
                    <ProgressBar pct={pct} label={`${g.goal_name}: ${pct}% saved`} />
                    <span className={styles.goalText}>
                      {formatMoney(g.goal_current_amount)} of {formatMoney(g.goal_target_amount)}
                    </span>
                  </div>
                );
              })}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
