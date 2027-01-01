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

/** An expense can have no budget. */
export const budgetLabel = (name) => name ?? "No budget";

/** Groups spending into the days of a period, or the months of a year: [{ spent, budgets: [{ name, amount }] }]. */
function split(spending, { to }, byYear) {
  const count = byYear ? 12 : Number(to.slice(8));
  const slots = Array.from({ length: count }, () => ({ spent: 0, budgets: [] }));
  for (const { date, budget_name, amount } of spending) {
    const slot = slots[Number(date.slice(byYear ? 5 : 8)) - 1];
    slot.spent += amount;
    slot.budgets.push({ name: budgetLabel(budget_name), amount });
  }
  for (const slot of slots) slot.budgets.sort((a, b) => b.amount - a.amount);
  return slots;
}

/** `elapsed` is how many days of the period (or months of the year) have begun. */
export function getProgress({ byYear, range }, today) {
  const started = range.from <= today;
  const ongoing = started && today <= range.to;
  const length = byYear ? 12 : Number(range.to.slice(8));
  let elapsed = 0;
  if (started) elapsed = ongoing ? Number(byYear ? today.slice(5, 7) : today.slice(8)) : length;
  return { ongoing, elapsed };
}

/** What the spending chart draws, from the response of GET /dashboard/spending. */
export function buildChart({ spending, previous_spending }, period) {
  return {
    slots: split(spending, period.range, period.byYear),
    previousSlots: split(previous_spending, period.previousRange, period.byYear),
  };
}

/** "↓ 14% vs October" */
export function changeText(now, before, versus) {
  if (!before) return `Nothing in ${versus}`;
  const percent = percentOf(Math.abs(now - before), before);
  return percent === 0 ? `Same as ${versus}` : `${now < before ? "↓" : "↑"} ${percent}% vs ${versus}`;
}
