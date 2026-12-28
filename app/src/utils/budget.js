import { formatMoney } from "./format";

/** "over", "warn" or "ok". Over wins, because the API sets both flags on an over-limit budget. */
export function budgetState(budget) {
  if (budget.is_over_limit) return "over";
  if (budget.is_limit_reached) return "warn";
  return "ok";
}

/** "₹650 over" or "₹280 left" */
export function remainingText(budget) {
  const remaining = budget.budget_remaining_amount;
  return remaining < 0 ? `${formatMoney(-remaining)} over` : `${formatMoney(remaining)} left`;
}

/** "79%", or a dash for a limit of 0, which has no percentage. */
export function percentText(percent) {
  return percent == null ? "—" : `${Math.round(percent)}%`;
}
