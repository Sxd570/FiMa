import client from "./client";

/**
 * GET /transactions/{user_id}?limit&offset&from_date&to_date&budget_id
 * → { transactions: [{ transaction_id, budget_name, transaction_type, transaction_info,
 *     transaction_amount, transaction_date }], has_more }
 * Newest first. Dates are inclusive "YYYY-MM-DD". Only transactions linked to a budget are returned.
 */
export const getTransactions = async (userId, params) => {
  const response = await client.get(`/transactions/${userId}`, { params });
  return response.data;
};

/**
 * POST /transactions/{user_id} → { message, transaction_id }
 * An expense adds its amount to the budget's spent total; income doesn't change the budget.
 * (The API's update and delete transaction endpoints aren't implemented yet.)
 */
export const createTransaction = async (
  userId,
  { budget_id, transaction_type, transaction_info, transaction_amount, transaction_date }
) => {
  const response = await client.post(`/transactions/${userId}`, {
    budget_id,
    transaction_type,
    transaction_info,
    transaction_amount,
    transaction_date,
  });
  return response.data;
};
