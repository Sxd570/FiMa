from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field
from typing import Optional
from uuid import UUID

from domain.goal_domain import GoalDomain
from models.goal_models import (
    GetGoalsOverviewResponse,
    GetGoalDetailsResponse,
    CreateGoalResponse,
    DeleteGoalResponse,
    EditGoalResponse,
    AddAmountToGoalResponse,
)
from utils.logger import Logger


logger = Logger(__name__)
_goal_domain = GoalDomain()


def get_goals_overview(
    user_id: UUID = Field(..., description="ID of the user."),
) -> GetGoalsOverviewResponse:
    """Summarize all of a user's savings goals. Read-only.

    Returns the number of goals, how many are completed (saved amount has
    reached the target), the total saved across all goals, and the sum of
    all goal targets.

    Use when the user asks about their savings goals overall. Does not
    list individual goals.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab"
            }
        Output:
            {
                "total_goals_count": 3,
                "total_goals_completed": 1,
                "total_amount_saved": 3200.0,
                "total_goal_amount": 10000.0
            }
    """
    try:
        response = _goal_domain.get_goals_overview(user_id=user_id)
        return response
    except Exception as e:
        logger.error(f"Error in tool get_goals_overview: {str(e)}")
        raise


def get_goal_details(
    user_id: UUID = Field(..., description="ID of the user."),
    limit: int = Field(
        15,
        gt=0,
        le=100,
        description="Maximum number of goals to return (1-100, default 15).",
    ),
    offset: int = Field(
        0,
        ge=0,
        description="Number of goals to skip, for paging (default 0).",
    ),
) -> GetGoalDetailsResponse:
    """List a user's individual savings goals. Read-only.

    Each goal includes its ID, name, description, target amount, saved
    amount, remaining amount, percentage complete, and whether it is
    reached. has_more is true when more goals exist beyond this page.

    Use when the user asks about specific goals, or when a goal_id is
    needed for another goal action.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "limit": 1
            }
        Output:
            {
                "goal_details": [
                    {
                        "goal_id": "b2c3d4e5-1111-2222-3333-444455556666",
                        "goal_name": "Emergency Fund",
                        "goal_description": "Six months of expenses",
                        "goal_target_amount": 6000.0,
                        "goal_current_amount": 1500.0,
                        "goal_remaining_amount": 4500.0,
                        "goal_percentage": 25.0,
                        "is_goal_reached": false
                    }
                ],
                "has_more": true
            }
    """
    try:
        response = _goal_domain.get_goal_details(
            user_id=user_id,
            limit=limit,
            offset=offset,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool get_goal_details: {str(e)}")
        raise


def create_goal(
    user_id: UUID = Field(..., description="ID of the user."),
    goal_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Name of the goal, 1-100 characters, e.g. 'Emergency Fund'.",
    ),
    goal_description: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="What the goal is for, 1-255 characters.",
    ),
    goal_target_amount: float = Field(
        ...,
        gt=1,
        description="Amount to save; must be greater than 1. Stored as a whole number.",
    ),
) -> CreateGoalResponse:
    """Create a new savings goal for a user.

    The goal starts with nothing saved. Goal names are unique per user,
    ignoring case and spaces; if the name already exists, nothing is
    created and status is "Goal already exists" instead of "success".

    Use only when the user asks to create a savings goal.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "goal_name": "Vacation",
                "goal_description": "Trip to Japan",
                "goal_target_amount": 4000
            }
        Output:
            {
                "status": "success"
            }
    """
    try:
        response = _goal_domain.create_goal(
            user_id=user_id,
            goal_name=goal_name,
            goal_description=goal_description,
            goal_target_amount=goal_target_amount,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool create_goal: {str(e)}")
        raise


def delete_goal(
    user_id: UUID = Field(..., description="ID of the user who owns the goal."),
    goal_id: UUID = Field(
        ..., description="ID of the goal to delete, as returned by get_goal_details."
    ),
) -> DeleteGoalResponse:
    """Permanently delete one of a user's savings goals.

    Removes the goal, including its saved total. This cannot be undone.
    Fails if the goal does not exist for this user.

    Use only when the user asks to delete a specific goal.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "goal_id": "b2c3d4e5-1111-2222-3333-444455556666"
            }
        Output:
            {
                "status": "success",
                "goal_id": "b2c3d4e5-1111-2222-3333-444455556666"
            }
    """
    try:
        response = _goal_domain.delete_goal(user_id=user_id, goal_id=goal_id)
        return response
    except Exception as e:
        logger.error(f"Error in tool delete_goal: {str(e)}")
        raise


def edit_goal(
    user_id: UUID = Field(..., description="ID of the user who owns the goal."),
    goal_id: UUID = Field(
        ..., description="ID of the goal to edit, as returned by get_goal_details."
    ),
    goal_name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="New name, 1-100 characters. Omit to keep the current name.",
    ),
    goal_description: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="New description, 1-255 characters. Omit to keep the current one.",
    ),
    goal_target_amount: Optional[float] = Field(
        None,
        gt=1,
        description="New target amount; must be greater than 1. Omit to keep the current target.",
    ),
    goal_current_amount: Optional[float] = Field(
        None,
        gt=1,
        description=(
            "New total saved amount; replaces the existing value and must be "
            "greater than 1. Omit to keep the current amount."
        ),
    ),
) -> EditGoalResponse:
    """Change the name, description, target, or saved amount of a user's goal.

    Only the fields provided are changed. goal_current_amount overwrites
    the saved total rather than adding to it. The goal is marked reached
    or not reached based on the resulting amounts. Fails if the goal does
    not exist for this user.

    Use only when the user asks to change a goal's details or correct its
    saved total. To record a new contribution, add_amount_to_goal adds to
    the existing total instead.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "goal_id": "b2c3d4e5-1111-2222-3333-444455556666",
                "goal_target_amount": 5000
            }
        Output:
            {
                "status": "success"
            }
    """
    try:
        response = _goal_domain.edit_goal(
            user_id=user_id,
            goal_id=goal_id,
            goal_name=goal_name,
            goal_description=goal_description,
            goal_target_amount=goal_target_amount,
            goal_current_amount=goal_current_amount,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool edit_goal: {str(e)}")
        raise


def add_amount_to_goal(
    user_id: UUID = Field(..., description="ID of the user who owns the goal."),
    goal_id: UUID = Field(
        ..., description="ID of the goal, as returned by get_goal_details."
    ),
    amount_to_add: float = Field(
        ...,
        gt=1,
        description="Amount to add to the saved total; must be greater than 1. Stored as a whole number.",
    ),
) -> AddAmountToGoalResponse:
    """Record a contribution toward one of a user's savings goals.

    Adds the amount to the goal's saved total and marks the goal reached
    once the total meets the target. The total may go above the target.
    This only updates the stored records; it does not move any money. Each
    call adds again, so repeating it double-counts. Fails if the goal
    does not exist for this user.

    Use only when the user asks to record money saved toward a goal.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "goal_id": "b2c3d4e5-1111-2222-3333-444455556666",
                "amount_to_add": 250
            }
        Output:
            {
                "status": "success"
            }
    """
    try:
        response = _goal_domain.add_amount_to_goal(
            user_id=user_id,
            goal_id=goal_id,
            amount_to_add=amount_to_add,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool add_amount_to_goal: {str(e)}")
        raise


def register_goal_tools(mcp: FastMCP) -> None:
    """
    Register goal tools on a FastMCP instance.
    """
    mcp.tool(
        get_goals_overview,
        title="Get Goals Overview",
        annotations=ToolAnnotations(
            title="Get Goals Overview",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        get_goal_details,
        title="Get Goal Details",
        annotations=ToolAnnotations(
            title="Get Goal Details",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        create_goal,
        title="Create Goal",
        annotations=ToolAnnotations(
            title="Create Goal",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=False,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        delete_goal,
        title="Delete Goal",
        annotations=ToolAnnotations(
            title="Delete Goal",
            readOnlyHint=False,
            destructiveHint=True,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        edit_goal,
        title="Edit Goal",
        annotations=ToolAnnotations(
            title="Edit Goal",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        add_amount_to_goal,
        title="Add Amount to Goal",
        annotations=ToolAnnotations(
            title="Add Amount to Goal",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=False,
            openWorldHint=False,
        ),
    )
