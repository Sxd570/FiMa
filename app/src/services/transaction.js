import client from "./client";

/**
 * GET /transaction?page_number&page_size&from_date&to_date&budget_id&transaction_type
 * → { transactions: [{ transaction_id, budget_id, budget_name, transaction_type, transaction_info,
 *     transaction_amount, transaction_date }], has_more }
 * Newest first. Dates are inclusive "YYYY-MM-DD". Income can have no budget (null id and name).
 */
export const getTransactions = async (params, { signal } = {}) => {
  const response = await client.get("/transaction", { params, signal });
  return response.data;
};

/**
 * POST /transaction → { message, transaction_id }
 * An expense needs a budget_id and adds its amount to that budget's spent total.
 * (The API's update and delete transaction endpoints aren't implemented yet.)
 */
export const createTransaction = async ({
  budget_id,
  transaction_type,
  transaction_info,
  transaction_amount,
  transaction_date,
}) => {
  const response = await client.post("/transaction", {
    budget_id,
    transaction_type,
    transaction_info,
    transaction_amount,
    transaction_date,
  });
  return response.data;
};
