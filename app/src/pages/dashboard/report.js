import { monthLabel, monthName, monthRange, percentOf, shiftMonth } from "../../utils/format";

/** Dates and names of the month or year being shown, and of the one before it. */
export function getPeriod(month, byYear) {
  if (byYear) {
    const year = month.slice(0, 4);
    const previous = String(Number(year) - 1);
    return {
      byYear,
      key: year,
      name: year,
      label: year,
      previousName: previous,
      previousKey: previous,
      range: { from: `${year}-01-01`, to: `${year}-12-31` },
      previousRange: { from: `${previous}-01-01`, to: `${previous}-12-31` },
    };
  }
  const previous = shiftMonth(month, -1);
  return {
    byYear,
    key: month,
    name: monthName(month),
    label: monthLabel(month),
    previousName: monthName(previous),
    previousKey: previous,
    range: monthRange(month),
    previousRange: monthRange(previous),
  };
}

const sum = (transactions) => transactions.reduce((total, t) => total + t.transaction_amount, 0);
const ofType = (transactions, type) => transactions.filter((t) => t.transaction_type === type);

/** The budgets spent on, as [{ name, amount }] with the largest first. */
export function spentByBudget(transactions) {
  const totals = new Map();
  for (const t of ofType(transactions, "expense")) {
    totals.set(t.budget_name, (totals.get(t.budget_name) ?? 0) + t.transaction_amount);
  }
  return [...totals].map(([name, amount]) => ({ name, amount })).sort((a, b) => b.amount - a.amount);
}

/** Splits a period into its days, or a year into its months: [{ transactions, spent }]. */
function split(transactions, { to }, byYear) {
  const count = byYear ? 12 : Number(to.slice(8));
  const slots = Array.from({ length: count }, () => []);
  for (const t of transactions) {
    slots[Number(byYear ? t.transaction_date.slice(5, 7) : t.transaction_date.slice(8)) - 1].push(t);
  }
  return slots.map((list) => ({ transactions: list, spent: sum(ofType(list, "expense")) }));
}

/**
 * Everything the dashboard shows about a period. `elapsed` is how many of its days
 * (or months) have begun. While a period is still going, its totals are compared
 * with the same part of the one before.
 */
export function buildReport({ transactions, previousTransactions, period, today }) {
  const { byYear, range, previousRange } = period;
  const slots = split(transactions, range, byYear);
  const previousSlots = split(previousTransactions, previousRange, byYear);

  const started = range.from <= today;
  const ongoing = started && today < range.to;
  let elapsed = 0;
  if (started) elapsed = ongoing ? Number(byYear ? today.slice(5, 7) : today.slice(8)) : slots.length;

  // "27" for a month or "11-27" for a year, which sort in date order.
  const position = (date) => date.slice(byYear ? 5 : 8);
  const comparable = ongoing
    ? previousTransactions.filter((t) => position(t.transaction_date) <= position(today))
    : previousTransactions;

  const totals = (list) => ({ spent: sum(ofType(list, "expense")), earned: sum(ofType(list, "income")) });

  return {
    slots,
    previousSlots,
    elapsed,
    ongoing,
    totals: totals(transactions),
    comparable: totals(comparable),
    average: elapsed ? totals(transactions).spent / elapsed : 0,
    previousAverage: totals(previousTransactions).spent / previousSlots.length,
    recent: transactions,
    highest: ofType(transactions, "expense").sort((a, b) => b.transaction_amount - a.transaction_amount),
  };
}

/** "↓ 14% vs October" */
export function changeText(now, before, versus) {
  if (!before) return `Nothing in ${versus}`;
  const percent = percentOf(Math.abs(now - before), before);
  return percent === 0 ? `Same as ${versus}` : `${now < before ? "↓" : "↑"} ${percent}% vs ${versus}`;
}
