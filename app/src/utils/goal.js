import { formatMoney, monthsBetween, todayISO } from "./format";

/** Whole percentage, kept at 99 until the goal is really reached. */
export function goalPercent(goal) {
  const percent = Math.round(goal.goal_percentage);
  return goal.is_goal_reached ? percent : Math.min(percent, 99);
}

/** Months left to save, counting from next month: 0 is this month, below 0 is late. Null without a target month. */
export function monthsLeft(goal, today = todayISO()) {
  return goal.goal_target_date ? monthsBetween(today, goal.goal_target_date) : null;
}

/** The target month has passed and there is still money left to save. */
export function isOverdue(goal, today) {
  const months = monthsLeft(goal, today);
  return months !== null && months < 0 && !goal.is_goal_reached;
}

/** "₹27,500", what to save each month to have `amount` in time, rounded up to the next hundred. */
export function savePerMonth(amount, months) {
  return formatMoney(Math.ceil(amount / months / 100) * 100);
}

/** Ways to sort goals. `compare(today)` gives the function to sort with. */
export const GOAL_SORTS = {
  closest: { label: "Closest to done", compare: () => (a, b) => b.goal_percentage - a.goal_percentage },
  soonest: {
    label: "Due soonest",
    // Goals without a target month go last.
    compare: (today) => (a, b) => (monthsLeft(a, today) ?? 1e6) - (monthsLeft(b, today) ?? 1e6),
  },
  most: {
    label: "Most left to save",
    compare: () => (a, b) => b.goal_remaining_amount - a.goal_remaining_amount,
  },
};
