import client from "./client";

/**
 * GET /budget/{user_id}/overview?month=YYYY-MM
 * → { budget_total_budget, budget_total_spent, budget_near_limit_count,
 *     budget_over_limit_count, budget_remaining_amount, budget_percentage_spent, budget_date }
 * remaining and percentage are null when the month has no budgets.
 */
export const getBudgetOverview = async (userId, month) => {
  const response = await client.get(`/budget/${userId}/overview`, { params: { month } });
  return response.data;
};

/**
 * GET /budget/{user_id}/details?month=YYYY-MM&limit&offset
 * → { budget_details: [{ budget_id, budget_name, budget_allocated_amount, budget_spent_amount,
 *     budget_allocated_month, budget_remaining_amount, is_limit_reached, is_over_limit,
 *     budget_percentage_spent }], has_more }
 * is_limit_reached = at least 90% spent; is_over_limit = spent at or above the limit.
 */
export const getBudgetDetails = async (userId, month, limit = 100, offset = 0) => {
  const response = await client.get(`/budget/${userId}/details`, {
    params: { month, limit, offset },
  });
  return response.data;
};

/**
 * POST /budget/{user_id}/create → { message, budget_id }
 * The id is derived from user + name + month, so a duplicate name in the same month fails.
 */
export const createBudgetService = async (userId, { budget_name, budget_month, budget_limit, description }) => {
  const response = await client.post(`/budget/${userId}/create`, {
    budget_name,
    budget_month,
    budget_limit,
    description,
  });
  return response.data;
};

/** PATCH /budget/{user_id}/edit_limit/{budget_id} → { message }. The API can't rename a budget. */
export const editBudgetLimit = async (userId, budgetId, newLimit) => {
  const response = await client.patch(`/budget/${userId}/edit_limit/${budgetId}`, {
    new_budget_limit: newLimit,
  });
  return response.data;
};

/** DELETE /budget/{user_id}/delete/{budget_id} → { message }. Fails while transactions still point at the budget. */
export const deleteBudget = async (userId, budgetId) => {
  const response = await client.delete(`/budget/${userId}/delete/${budgetId}`);
  return response.data;
};
