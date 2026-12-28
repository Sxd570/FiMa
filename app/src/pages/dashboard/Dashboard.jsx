import { useState } from "react";
import { Link } from "react-router-dom";
import Chip from "../../components/Chip";
import Icon from "../../components/Icon";
import LoadError from "../../components/LoadError";
import MonthPicker from "../../components/MonthPicker";
import Notice from "../../components/Notice";
import PageHeader from "../../components/PageHeader";
import ProgressBar from "../../components/ProgressBar";
import useLoad from "../../hooks/useLoad";
import AddTransaction from "../transaction/AddTransaction";
import ui from "../../components/ui.module.css";
import styles from "./Dashboard.module.css";
import { getBudgetOverview, getBudgets } from "../../services/budget";
import { getDetails } from "../../services/details";
import { getGoal, getGoals } from "../../services/goal";
import { getTransactions } from "../../services/transaction";
import { percentText } from "../../utils/budget";
import { formatMoney, monthLabel, monthName, monthRange, shortDate, todayISO } from "../../utils/format";
import { goalPercent } from "../../utils/goal";

const RECENT_COUNT = 5;
const GOAL_COUNT = 3;

async function loadSummary(month, signal) {
  const [overview, list] = await Promise.all([getBudgetOverview(month, { signal }), getBudgets(month, { signal })]);
  return { overview, count: list.budgets.length };
}

async function loadRecent(month, signal) {
  const { from, to } = monthRange(month);
  const params = { page_number: 1, page_size: RECENT_COUNT, from_date: from, to_date: to };
  return (await getTransactions(params, { signal })).transactions;
}

async function loadGoals(_key, signal) {
  const list = await getGoals({ signal });
  return getDetails(list.goals.map((g) => g.goal_id), getGoal, signal);
}

function Summary({ month, summary: { data, error, reload } }) {
  if (error) return <LoadError message={error} onRetry={reload} />;
  if (!data) return <Notice>Loading budgets…</Notice>;
  if (data.count === 0) {
    return (
      <Notice title={`No budgets for ${monthLabel(month)}`}>
        <Link to="/budgets" className={styles.link}>
          Go to budgets →
        </Link>
      </Notice>
    );
  }

  const { overview, count } = data;
  const percent = overview.budget_percentage_spent;
  const remaining = overview.budget_remaining_amount;
  const over = overview.budget_over_limit_count;
  const near = overview.budget_near_limit_count;

  return (
    <section aria-label="Budget summary" className={styles.stats}>
      <div className={`${ui.card} ${styles.stat}`}>
        <span className={styles.statLabel}>Budgeted</span>
        <span className={styles.statValue}>{formatMoney(overview.budget_total_budget)}</span>
        <span className={styles.statNote}>
          Across {count} {count === 1 ? "budget" : "budgets"}
        </span>
      </div>
      <div className={`${ui.card} ${styles.stat}`}>
        <span className={styles.statLabel}>Spent</span>
        <span className={styles.statValue}>{formatMoney(overview.budget_total_spent)}</span>
        <div className={styles.statBar}>
          <ProgressBar percent={percent ?? 100} tone={remaining < 0 ? "over" : "ok"} thin />
          <span>{percentText(percent)}</span>
        </div>
      </div>
      <div className={`${ui.card} ${styles.stat}`}>
        <span className={styles.statLabel}>Remaining</span>
        <span className={`${styles.statValue} ${remaining < 0 ? styles.negative : styles.positive}`}>
          {formatMoney(remaining)}
        </span>
        <span className={styles.statNote}>
          {remaining < 0 ? "Over budget" : "Left"} for {monthName(month)}
        </span>
      </div>
      <div className={`${ui.card} ${styles.stat}`}>
        <span className={styles.statLabel}>Needs attention</span>
        <div className={styles.chips}>
          {over > 0 && <Chip tone="over">{over} over limit</Chip>}
          {near > 0 && <Chip tone="warn">{near} near limit</Chip>}
          {!over && !near && <Chip tone="ok">All on track</Chip>}
        </div>
        <Link to="/budgets" className={styles.link}>
          Review budgets →
        </Link>
      </div>
    </section>
  );
}

/** Card for a chart the API has no endpoint for yet. `children` is a small drawing of it. */
function ComingSoon({ title, text, className, children }) {
  return (
    <div className={`${ui.card} ${styles.panel} ${className}`}>
      <div className={styles.panelHeader}>
        <h2 className={ui.sectionTitle}>{title}</h2>
        <Chip>Coming soon</Chip>
      </div>
      <div className={styles.comingSoon}>
        <svg width="120" height="120" viewBox="0 0 120 120" aria-hidden="true">
          {children}
        </svg>
        <p>{text}</p>
      </div>
    </div>
  );
}

function SpendingTrend() {
  return (
    <ComingSoon
      title="Spending trend"
      text="Your spending and income by week, month and year will show here."
      className={styles.wide}
    >
      <rect x="10" y="66" width="18" height="42" rx="3" className={styles.sketchLight} />
      <rect x="37" y="40" width="18" height="68" rx="3" className={styles.sketchDark} />
      <rect x="64" y="54" width="18" height="54" rx="3" className={styles.sketchLight} />
      <rect x="91" y="16" width="18" height="92" rx="3" className={styles.sketchDark} />
    </ComingSoon>
  );
}

function CategoryBreakdown() {
  return (
    <ComingSoon
      title="By category"
      text="A breakdown of spending per budget will show here."
      className={styles.narrow}
    >
      <circle cx="60" cy="60" r="44" className={styles.donutTrack} />
      <circle cx="60" cy="60" r="44" className={styles.donutSlice} transform="rotate(-90 60 60)" />
    </ComingSoon>
  );
}

/** Card with a "View all" link, showing `children` once `load` has something in it. */
function ListPanel({ title, to, className, load: { data, error, reload }, empty, children }) {
  return (
    <div className={`${ui.card} ${styles.panel} ${className}`}>
      <div className={styles.panelHeader}>
        <h2 className={ui.sectionTitle}>{title}</h2>
        <Link to={to} className={styles.link}>
          View all
        </Link>
      </div>
      {error && <LoadError message={error} onRetry={reload} />}
      {!error && !data && <p className={styles.message}>Loading…</p>}
      {data && (empty ? <p className={styles.message}>{empty}</p> : children)}
    </div>
  );
}

function RecentTransactions({ month, recent }) {
  return (
    <ListPanel
      title="Recent transactions"
      to="/transactions"
      className={styles.wide}
      load={recent}
      empty={recent.data?.length === 0 && `No transactions in ${monthLabel(month)}.`}
    >
      <ul className={styles.recent}>
        {recent.data?.map((t) => {
          const income = t.transaction_type === "income";
          return (
            <li key={t.transaction_id}>
              <div>
                <span className={styles.itemName}>{t.transaction_info}</span>
                <span className={styles.itemNote}>
                  {t.budget_name ?? "Income"} · {shortDate(t.transaction_date)}
                </span>
              </div>
              <span className={income ? `${styles.amount} ${styles.positive}` : styles.amount}>
                {income ? "+" : "−"}
                {formatMoney(t.transaction_amount)}
              </span>
            </li>
          );
        })}
      </ul>
    </ListPanel>
  );
}

function SavingsGoals() {
  const goals = useLoad(loadGoals, "goals", "Couldn’t load goals. Please try again.");
  const pending = goals.data?.filter((g) => !g.is_goal_reached).slice(0, GOAL_COUNT) ?? [];
  const noneText = goals.data?.length === 0 ? "No goals yet." : "Every goal has reached its target.";

  return (
    <ListPanel
      title="Savings goals"
      to="/goals"
      className={`${styles.narrow} ${styles.goals}`}
      load={goals}
      empty={pending.length === 0 && noneText}
    >
      {pending.map((g) => (
        <div key={g.goal_id} className={styles.goal}>
          <div className={styles.goalTop}>
            <span className={styles.itemName}>{g.goal_name}</span>
            <span className={styles.goalPercent}>{goalPercent(g)}%</span>
          </div>
          <ProgressBar percent={g.goal_percentage} />
          <span className={styles.itemNote}>
            {formatMoney(g.goal_current_amount)} of {formatMoney(g.goal_target_amount)}
          </span>
        </div>
      ))}
    </ListPanel>
  );
}

export default function Dashboard() {
  const [month, setMonth] = useState(() => todayISO().slice(0, 7));
  const [adding, setAdding] = useState(false);

  const summary = useLoad(loadSummary, month, "Couldn’t load budgets. Please try again.");
  const recent = useLoad(loadRecent, month, "Couldn’t load transactions. Please try again.");

  const handleAdded = () => {
    setAdding(false);
    summary.reload();
    recent.reload();
  };

  return (
    <>
      <PageHeader title="Overview" subtitle={`Where your money went in ${monthLabel(month)}.`}>
        <MonthPicker month={month} onChange={setMonth} />
        <button type="button" className={`${ui.button} ${ui.buttonLarge}`} onClick={() => setAdding(true)}>
          <Icon name="plus" strokeWidth={2.2} />
          Add transaction
        </button>
      </PageHeader>

      <Summary month={month} summary={summary} />

      <section className={styles.row}>
        <SpendingTrend />
        <CategoryBreakdown />
      </section>

      <section className={styles.row}>
        <RecentTransactions month={month} recent={recent} />
        <SavingsGoals />
      </section>

      {adding && <AddTransaction onClose={() => setAdding(false)} onAdded={handleAdded} />}
    </>
  );
}
