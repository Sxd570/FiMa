import client from "./client";

/** GET /goal/overview → { total_goals_count, total_goals_completed, total_amount_saved, total_goal_amount } */
export const getGoalsOverview = async ({ signal } = {}) => {
  const response = await client.get("/goal/overview", { signal });
  return response.data;
};

/** GET /goal?page_number&page_size → { goals: [{ goal_id, goal_name }], has_more } */
export const getGoals = async ({ pageNumber = 1, pageSize = 1000, signal } = {}) => {
  const response = await client.get("/goal", {
    params: { page_number: pageNumber, page_size: pageSize },
    signal,
  });
  return response.data;
};

/**
 * GET /goal/{goal_id}
 * → { goal_id, goal_name, goal_description, goal_target_amount, goal_current_amount,
 *     goal_remaining_amount, goal_percentage, is_goal_reached, goal_start_date, goal_target_date }
 * The dates are "YYYY-MM" months. Either can be null.
 */
export const getGoal = async (goalId, { signal } = {}) => {
  const response = await client.get(`/goal/${goalId}`, { signal });
  return response.data;
};

/**
 * POST /goal → { status }. The goal starts with nothing saved.
 * A name that is taken still answers 200, with the status "Goal already exists", so that becomes an error here.
 */
export const createGoal = async ({ goal_name, goal_description, goal_target_amount, goal_target_date }) => {
  const response = await client.post("/goal", {
    goal_name,
    goal_description,
    goal_target_amount,
    goal_target_date,
  });
  if (response.data.status !== "success") {
    const error = new Error(response.data.status);
    error.userMessage = "This name is already taken by a goal, or was used by one you renamed. Choose another.";
    throw error;
  }
  return response.data;
};

/** PUT /goal/{goal_id} → { status }. Only the fields sent are changed. 409 if another goal has the name. */
export const editGoal = async (
  goalId,
  { goal_name, goal_description, goal_target_amount, goal_current_amount, goal_target_date }
) => {
  const response = await client.put(`/goal/${goalId}`, {
    goal_name,
    goal_description,
    goal_target_amount,
    goal_current_amount,
    goal_target_date,
  });
  return response.data;
};

/** PATCH /goal/{goal_id} → { status }. Adds to what is already saved. */
export const addMoneyToGoal = async (goalId, amount) => {
  const response = await client.patch(`/goal/${goalId}`, { amount_to_add: amount });
  return response.data;
};

/** DELETE /goal/{goal_id} → { status, goal_id } */
export const deleteGoal = async (goalId) => {
  const response = await client.delete(`/goal/${goalId}`);
  return response.data;
};
