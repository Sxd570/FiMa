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

/**
 * PUT /transaction/{transaction_id} → { message, transaction_id }
 * Only the fields sent are changed, and the budgets' spent totals follow.
 * 409 if another request changed the transaction at the same moment.
 */
export const editTransaction = async (
  transactionId,
  { budget_id, transaction_type, transaction_info, transaction_amount, transaction_date }
) => {
  const response = await client.put(`/transaction/${transactionId}`, {
    budget_id,
    transaction_type,
    transaction_info,
    transaction_amount,
    transaction_date,
  });
  return response.data;
};

/** DELETE /transaction/{transaction_id} → { message, transaction_id }. An expense is taken off its budget. */
export const deleteTransaction = async (transactionId) => {
  const response = await client.delete(`/transaction/${transactionId}`);
  return response.data;
};
