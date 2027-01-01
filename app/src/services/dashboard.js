import client from "./client";

// A `period` is a month ("2026-12") or a whole year ("2026").

/**
 * GET /dashboard/overview?period
 * → { period, previous_period, total_spent, total_earned, total_saved, average_spent,
 *     previous_total_spent, previous_total_earned, previous_average_spent }
 * While the period is still going, the previous totals cover only the same part of the one before.
 */
export const getDashboardOverview = async (period, { signal } = {}) => {
  const response = await client.get("/dashboard/overview", { params: { period }, signal });
  return response.data;
};

/**
 * GET /dashboard/spending?period
 * → { period, previous_period, spending: [{ date, budget_name, amount }], previous_spending, budgets: [{ budget_name, amount }] }
 * `date` is a day for a month and a month for a year. Dates without spending are left out.
 */
export const getDashboardSpending = async (period, { signal } = {}) => {
  const response = await client.get("/dashboard/spending", { params: { period }, signal });
  return response.data;
};

/** GET /dashboard/transactions?period&sort&limit → { transactions }. `sort` is "recent", or "highest" for the largest expenses. */
export const getDashboardTransactions = async ({ period, sort, limit }, { signal } = {}) => {
  const response = await client.get("/dashboard/transactions", { params: { period, sort, limit }, signal });
  return response.data;
};

/** GET /dashboard/goals?sort&limit → { goals }, unfinished ones only. `sort` is "closest" or "soonest". */
export const getDashboardGoals = async ({ sort, limit }, { signal } = {}) => {
  const response = await client.get("/dashboard/goals", { params: { sort, limit }, signal });
  return response.data;
};
