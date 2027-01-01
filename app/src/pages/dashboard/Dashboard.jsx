import { useState } from "react";
import { Link } from "react-router-dom";
import Chip from "../../components/Chip";
import LoadError from "../../components/LoadError";
import MonthPicker from "../../components/MonthPicker";
import Notice from "../../components/Notice";
import PageHeader from "../../components/PageHeader";
import ProgressBar from "../../components/ProgressBar";
import Segmented from "../../components/Segmented";
import Select from "../../components/Select";
import useLoad from "../../hooks/useLoad";
import SpendingChart from "./SpendingChart";
import TransactionLine from "./TransactionLine";
import ui from "../../components/ui.module.css";
import styles from "./Dashboard.module.css";
import {
  getDashboardGoals,
  getDashboardOverview,
  getDashboardSpending,
  getDashboardTransactions,
} from "../../services/dashboard";
import { formatMoney, percentOf, shortMonth, todayISO } from "../../utils/format";
import { GOAL_SORTS, goalPercent, isOverdue } from "../../utils/goal";
import { budgetLabel, buildChart, changeText, getPeriod, getProgress } from "./report";

const PERIODS = [
  { value: "month", label: "Month" },
  { value: "year", label: "Year" },
];

const TRANSACTION_LISTS = [
  { value: "recent", label: "Recent" },
  { value: "highest", label: "Highest" },
];

const GOAL_LISTS = ["closest", "soonest"].map((value) => ({ value, label: GOAL_SORTS[value].label }));

const TRANSACTION_COUNT = 5;
const GOAL_COUNT = 3;

const BUDGET_COLORS = ["#14A397", "#3B82F6", "#F59E0B", "#8B5CF6", "#EC4899"];
const OTHER_COLOR = "#94A3B8";

async function loadPeriod(period, signal) {
  const [overview, spending] = await Promise.all([
    getDashboardOverview(period, { signal }),
    getDashboardSpending(period, { signal }),
  ]);
  return { overview, spending };
}

// The key is "period sort", so changing either one loads the list again.
const loadTransactions = (key, signal) => {
  const [period, sort] = key.split(" ");
  return getDashboardTransactions({ period, sort, limit: TRANSACTION_COUNT }, { signal });
};

const loadGoals = (sort, signal) => getDashboardGoals({ sort, limit: GOAL_COUNT }, { signal });

function Headline({ label, value, children }) {
  return (
    <div className={`${ui.card} ${styles.stat}`}>
      <span className={styles.statLabel}>{label}</span>
      <span className={styles.statValue}>{value}</span>
      {children}
    </div>
  );
}

function Headlines({ period, overview, ongoing, elapsed }) {
  const versus = ongoing ? `${period.previousName} so far` : period.previousName;
  const change = (now, before) => (elapsed ? changeText(now, before, versus) : "Nothing yet");
  const spentText = change(overview.total_spent, overview.previous_total_spent);
  const saved = overview.total_saved;
  let savedText = `${percentOf(saved, overview.total_earned)}% of what you earned`;
  if (saved < 0) savedText = "More spent than earned";
  if (!elapsed) savedText = "Nothing yet";

  return (
    <section aria-label="Headline numbers" className={styles.stats}>
      <Headline label="Spent" value={formatMoney(overview.total_spent)}>
        {spentText.startsWith("↓") ? (
          <Chip tone="ok">{spentText}</Chip>
        ) : (
          <span className={styles.statNote}>{spentText}</span>
        )}
      </Headline>
      <Headline label="Earned" value={formatMoney(overview.total_earned)}>
        <span className={styles.statNote}>{change(overview.total_earned, overview.previous_total_earned)}</span>
      </Headline>
      <Headline label="Saved" value={formatMoney(saved)}>
        <span className={styles.statNote}>{savedText}</span>
      </Headline>
      <Headline label={period.byYear ? "Monthly average" : "Daily average"} value={formatMoney(overview.average_spent)}>
        <span className={styles.statNote}>
          {period.previousName}: {formatMoney(overview.previous_average_spent)} a {period.byYear ? "month" : "day"}
        </span>
      </Headline>
    </section>
  );
}

function Transactions({ period, colorOf }) {
  const [list, setList] = useState("recent");
  const { data, error, reload } = useLoad(
    loadTransactions,
    `${period.key} ${list}`,
    "Couldn’t load transactions. Please try again."
  );

  return (
    <section aria-label="Transactions" className={`${ui.card} ${styles.panel} ${styles.wide}`}>
      <div className={styles.panelHeader}>
        <h2 className={ui.sectionTitle}>Transactions</h2>
        <Select label="Show" hideLabel options={TRANSACTION_LISTS} value={list} onChange={setList} />
      </div>
      {error && <LoadError message={error} onRetry={reload} />}
      {!error && !data && <p className={styles.hint}>Loading transactions…</p>}
      {data?.transactions.length === 0 && (
        <p className={styles.hint}>
          No {list === "highest" ? "expenses" : "transactions"} in {period.label}.
        </p>
      )}
      <ul className={styles.list}>
        {data?.transactions.map((t) => (
          <TransactionLine key={t.transaction_id} transaction={t} color={colorOf(budgetLabel(t.budget_name))} />
        ))}
      </ul>
      <Link to="/transactions" className={styles.link}>
        View all transactions
      </Link>
    </section>
  );
}

function GoalsProgress() {
  const [sort, setSort] = useState("closest");
  const { data, error, reload } = useLoad(loadGoals, sort, "Couldn’t load goals. Please try again.");

  return (
    <section aria-label="Goals progress" className={`${ui.card} ${styles.panel} ${styles.narrow}`}>
      <div className={styles.panelHeader}>
        <h2 className={ui.sectionTitle}>Goals progress</h2>
        <Select label="Show goals" hideLabel options={GOAL_LISTS} value={sort} onChange={setSort} />
      </div>
      {error && <LoadError message={error} onRetry={reload} />}
      {!error && !data && <p className={styles.hint}>Loading goals…</p>}
      {data?.goals.length === 0 && <p className={styles.hint}>No goals in progress.</p>}
      {data?.goals.map((g) => {
        const overdue = isOverdue(g);
        return (
          <div key={g.goal_id} className={styles.goal}>
            <div className={styles.goalTop}>
              <span>{g.goal_name}</span>
              <span>{goalPercent(g)}%</span>
            </div>
            <ProgressBar percent={g.goal_percentage} tone={overdue ? "warn" : "ok"} />
            <div className={styles.goalBottom}>
              <span>
                {formatMoney(g.goal_current_amount)} of {formatMoney(g.goal_target_amount)}
              </span>
              {g.goal_target_date && (
                <span className={overdue ? styles.overdue : undefined}>
                  {overdue ? "Overdue since" : "By"} {shortMonth(g.goal_target_date)}
                </span>
              )}
            </div>
          </div>
        );
      })}
      <Link to="/goals" className={styles.link}>
        View all goals
      </Link>
    </section>
  );
}

export default function Dashboard() {
  const today = todayISO();
  const [month, setMonth] = useState(today.slice(0, 7));
  const [periodType, setPeriodType] = useState("month");
  const byYear = periodType === "year";
  const period = getPeriod(month, byYear);

  const { data, error, reload } = useLoad(loadPeriod, period.key, "Couldn’t load the dashboard. Please try again.");
  const progress = getProgress(period, today);

  // Largest first: the five budgets with the most spending get a colour of their own.
  const budgets = data?.spending.budgets.map((b) => budgetLabel(b.budget_name)) ?? [];
  const colorOf = (name) => BUDGET_COLORS[budgets.indexOf(name)] ?? OTHER_COLOR;
  const legend = budgets.slice(0, BUDGET_COLORS.length).map((name) => ({ name, color: colorOf(name) }));
  if (budgets.length > legend.length) legend.push({ name: "Other", color: OTHER_COLOR });

  return (
    <>
      <PageHeader title="Dashboard">
        <Segmented small onPage label="Period" options={PERIODS} value={periodType} onChange={setPeriodType} />
        <MonthPicker month={month} onChange={setMonth} byYear={byYear} />
      </PageHeader>

      {error && <LoadError message={error} onRetry={reload} />}
      {!error && !data && <Notice>Loading dashboard…</Notice>}
      {data && (
        <>
          <Headlines period={period} overview={data.overview} {...progress} />
          <SpendingChart
            key={period.key}
            period={period}
            report={{ ...buildChart(data.spending, period), ...progress }}
            budgets={budgets}
            legend={legend}
            colorOf={colorOf}
          />
        </>
      )}

      <div className={styles.row}>
        <Transactions period={period} colorOf={colorOf} />
        <GoalsProgress />
      </div>
    </>
  );
}
