/** Whole percentage, kept at 99 until the goal is really reached. */
export function goalPercent(goal) {
  const percent = Math.round(goal.goal_percentage);
  return goal.is_goal_reached ? percent : Math.min(percent, 99);
}
