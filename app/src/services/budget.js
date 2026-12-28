import client from "./client";

/**
 * GET /budget/overview?month=YYYY-MM
 * → { budget_total_budget, budget_total_spent, budget_near_limit_count,
 *     budget_over_limit_count, budget_remaining_amount, budget_percentage_spent, budget_date }
 * remaining and percentage are null when the month has no budgets.
 */
export const getBudgetOverview = async (month, { signal } = {}) => {
  const response = await client.get("/budget/overview", { params: { month }, signal });
  return response.data;
};

/**
 * GET /budget?month=YYYY-MM&page_number&page_size
 * → { budgets: [{ budget_id, budget_name }], has_more }
 */
export const getBudgets = async (month, { pageNumber = 1, pageSize = 1000, signal } = {}) => {
  const response = await client.get("/budget", {
    params: { month, page_number: pageNumber, page_size: pageSize },
    signal,
  });
  return response.data;
};

/**
 * GET /budget/{budget_id}
 * → { budget_id, budget_name, budget_allocated_amount, budget_spent_amount, budget_allocated_month,
 *     budget_remaining_amount, is_limit_reached, is_over_limit, budget_percentage_spent }
 */
export const getBudget = async (budgetId, { signal } = {}) => {
  const response = await client.get(`/budget/${budgetId}`, { signal });
  return response.data;
};

/** POST /budget → { message, budget_id }. 409 if the month already has a budget with this name. */
export const createBudget = async ({ budget_name, budget_month, budget_limit, description }) => {
  const response = await client.post("/budget", {
    budget_name,
    budget_month,
    budget_limit,
    description,
  });
  return response.data;
};

/** PATCH /budget/{budget_id} → { message }. The API can't rename a budget. */
export const editBudgetLimit = async (budgetId, newLimit) => {
  const response = await client.patch(`/budget/${budgetId}`, { new_budget_limit: newLimit });
  return response.data;
};

/** DELETE /budget/{budget_id} → { message }. 409 while transactions still point at the budget. */
export const deleteBudget = async (budgetId) => {
  const response = await client.delete(`/budget/${budgetId}`);
  return response.data;
};
