import client from "./client";

/** GET /goals/overview/{user_id} → { total_goals_count, total_goals_completed, total_amount_saved, total_goal_amount } */
export const getGoalsOverview = async (userId) => {
  const response = await client.get(`/goals/overview/${userId}`);
  return response.data;
};

/**
 * GET /goals/{user_id}?limit&offset
 * → { goal_details: [{ goal_id, goal_name, goal_description, goal_target_amount, goal_current_amount,
 *     goal_remaining_amount, goal_percentage, is_goal_reached }], has_more }
 */
export const getGoals = async (userId, limit = 100, offset = 0) => {
  const response = await client.get(`/goals/${userId}`, { params: { limit, offset } });
  return response.data;
};

/**
 * POST /goals/{user_id} → { status }
 * status is "success", or "Goal already exists" (still a 200) when the user has a goal with
 * the same name, ignoring case and spaces. The goal starts with nothing saved.
 */
export const createGoal = async (userId, { goal_name, goal_description, goal_target_amount }) => {
  const response = await client.post(`/goals/${userId}`, {
    goal_name,
    // The API marks this optional, but its database layer requires a string.
    goal_description: goal_description || "",
    goal_target_amount,
  });
  return response.data;
};

/** PUT /goals/{user_id} → { status }. Only the fields sent are changed; reached is recalculated. */
export const editGoal = async (
  userId,
  { goal_id, goal_name, goal_description, goal_target_amount, goal_current_amount }
) => {
  const response = await client.put(`/goals/${userId}`, {
    goal_id,
    goal_name,
    goal_description,
    goal_target_amount,
    goal_current_amount,
  });
  return response.data;
};

/** DELETE /goals/{user_id} with body { goal_id } → { status, goal_id } */
export const deleteGoal = async (userId, goalId) => {
  const response = await client.delete(`/goals/${userId}`, { data: { goal_id: goalId } });
  return response.data;
};

/** PATCH /goals/{user_id} with { goal_id, amount_to_add } → { status }. amount_to_add must be a whole number. */
export const addAmountToGoal = async (userId, goalId, amount) => {
  const response = await client.patch(`/goals/${userId}`, {
    goal_id: goalId,
    amount_to_add: Math.round(amount),
  });
  return response.data;
};
