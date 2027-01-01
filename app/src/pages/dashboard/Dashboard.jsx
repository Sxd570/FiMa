import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import Chip from "../../components/Chip";
import MonthPicker from "../../components/MonthPicker";
import PageHeader from "../../components/PageHeader";
import ProgressBar from "../../components/ProgressBar";
import Segmented from "../../components/Segmented";
import Select from "../../components/Select";
import SpendingChart from "./SpendingChart";
import TransactionLine from "./TransactionLine";
import ui from "../../components/ui.module.css";
import styles from "./Dashboard.module.css";
import { FAKE_TODAY, fakeGoals, getFakeTransactions } from "../../data/fakeDashboard";
import { formatMoney, percentOf, shortMonth } from "../../utils/format";
import { GOAL_SORTS, goalPercent, isOverdue } from "../../utils/goal";
import { buildReport, changeText, getPeriod, spentByBudget } from "./report";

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

function Headline({ label, value, children }) {
  return (
    <div className={`${ui.card} ${styles.stat}`}>
      <span className={styles.statLabel}>{label}</span>
      <span className={styles.statValue}>{value}</span>
      {children}
    </div>
  );
}

function Headlines({ period, report }) {
  const { totals, comparable, average, previousAverage, ongoing, elapsed } = report;
  const versus = ongoing ? `${period.previousName} so far` : period.previousName;
  const change = (kind) => (elapsed ? changeText(totals[kind], comparable[kind], versus) : "Nothing yet");
  const spentText = change("spent");
  const saved = totals.earned - totals.spent;
  let savedText = `${percentOf(saved, totals.earned)}% of what you earned`;
  if (saved < 0) savedText = "More spent than earned";
  if (!elapsed) savedText = "Nothing yet";

  return (
    <section aria-label="Headline numbers" className={styles.stats}>
      <Headline label="Spent" value={formatMoney(totals.spent)}>
        {spentText.startsWith("↓") ? (
          <Chip tone="ok">{spentText}</Chip>
        ) : (
          <span className={styles.statNote}>{spentText}</span>
        )}
      </Headline>
      <Headline label="Earned" value={formatMoney(totals.earned)}>
        <span className={styles.statNote}>{change("earned")}</span>
      </Headline>
      <Headline label="Saved" value={formatMoney(saved)}>
        <span className={styles.statNote}>{savedText}</span>
      </Headline>
      <Headline label={period.byYear ? "Monthly average" : "Daily average"} value={formatMoney(average)}>
        <span className={styles.statNote}>
          {period.previousName}: {formatMoney(previousAverage)} a {period.byYear ? "month" : "day"}
        </span>
      </Headline>
    </section>
  );
}

function Transactions({ period, report, colorOf }) {
  const [list, setList] = useState("recent");
  const shown = report[list].slice(0, TRANSACTION_COUNT);

  return (
    <section aria-label="Transactions" className={`${ui.card} ${styles.panel} ${styles.wide}`}>
      <div className={styles.panelHeader}>
        <h2 className={ui.sectionTitle}>Transactions</h2>
        <Select label="Show" hideLabel options={TRANSACTION_LISTS} value={list} onChange={setList} />
      </div>
      {shown.length === 0 && <p className={styles.hint}>No transactions in {period.label}.</p>}
      <ul className={styles.list}>
        {shown.map((t) => (
          <TransactionLine key={t.transaction_id} transaction={t} color={colorOf(t.budget_name)} />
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
  const goals = fakeGoals
    .filter((g) => !g.is_goal_reached)
    .sort(GOAL_SORTS[sort].compare(FAKE_TODAY))
    .slice(0, GOAL_COUNT);

  return (
    <section aria-label="Goals progress" className={`${ui.card} ${styles.panel} ${styles.narrow}`}>
      <div className={styles.panelHeader}>
        <h2 className={ui.sectionTitle}>Goals progress</h2>
        <Select label="Show goals" hideLabel options={GOAL_LISTS} value={sort} onChange={setSort} />
      </div>
      {goals.map((g) => {
        const overdue = isOverdue(g, FAKE_TODAY);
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
              <span className={overdue ? styles.overdue : undefined}>
                {overdue ? "Overdue since" : "By"} {shortMonth(g.goal_target_date)}
              </span>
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

/** Shows made-up data (src/data/fakeDashboard.js) until it is connected to the API. */
export default function Dashboard() {
  const [month, setMonth] = useState(FAKE_TODAY.slice(0, 7));
  const [periodType, setPeriodType] = useState("month");
  const byYear = periodType === "year";

  const { period, report, budgets } = useMemo(() => {
    const period = getPeriod(month, byYear);
    const transactions = getFakeTransactions(period.range.from, period.range.to);
    const previousTransactions = getFakeTransactions(period.previousRange.from, period.previousRange.to);
    return {
      period,
      report: buildReport({ transactions, previousTransactions, period, today: FAKE_TODAY }),
      // In a fixed order, so a budget keeps its colour in every period.
      budgets: spentByBudget(getFakeTransactions("", FAKE_TODAY)).map((b) => b.name),
    };
  }, [month, byYear]);

  const colorOf = (name) => BUDGET_COLORS[budgets.indexOf(name)] ?? OTHER_COLOR;

  return (
    <>
      <PageHeader title="Dashboard">
        <Segmented small onPage label="Period" options={PERIODS} value={periodType} onChange={setPeriodType} />
        <MonthPicker month={month} onChange={setMonth} byYear={byYear} />
      </PageHeader>

      <Headlines period={period} report={report} />
      <SpendingChart key={period.key} period={period} report={report} budgets={budgets} colorOf={colorOf} />

      <div className={styles.row}>
        <Transactions period={period} report={report} colorOf={colorOf} />
        <GoalsProgress />
      </div>
    </>
  );
}
