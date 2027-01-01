from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field
from typing import Optional
from uuid import UUID

from constants import MONTH_PATTERN
from domain.goal_domain import GoalDomain
from models.goal_models import (
    GetGoalsOverviewResponse,
    GetGoalsResponse,
    GoalDetail,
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
    """Summary of all of a user's savings goals. Read-only.

    Input:
        - user_id (str, UUID, required): ID of the user.

    Output:
        - total_goals_count (int): Number of goals.
        - total_goals_completed (int): Goals whose saved amount has reached the target.
        - total_amount_saved (float): Total saved across all goals.
        - total_goal_amount (float): Sum of all goal targets.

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


def get_goals(
    user_id: UUID = Field(..., description="ID of the user."),
    page_number: int = Field(
        1,
        ge=1,
        description="Page to return, default 1.",
    ),
    page_size: int = Field(
        10,
        gt=0,
        le=100,
        description="Number of goals per page (1-100), default 10.",
    ),
) -> GetGoalsResponse:
    """List of a user's savings goals, sorted by name. Read-only.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - page_number (int, optional): Page to return, 1 or more. Default 1.
        - page_size (int, optional): Number of goals per page, 1-100. Default 10.

    Output:
        - goals (list): One entry for each goal on the page.
            - goal_id (str, UUID): ID of the goal.
            - goal_name (str): Name of the goal.
        - has_more (bool): True when more goals exist on the next page.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "page_size": 1
            }
        Output:
            {
                "goals": [
                    {
                        "goal_id": "b2c3d4e5-1111-2222-3333-444455556666",
                        "goal_name": "Emergency Fund"
                    }
                ],
                "has_more": true
            }
    """
    try:
        response = _goal_domain.get_goals(
            user_id=user_id,
            page_number=page_number,
            page_size=page_size,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool get_goals: {str(e)}")
        raise


def get_goal_by_id(
    user_id: UUID = Field(..., description="ID of the user."),
    goal_id: UUID = Field(
        ..., description="ID of the goal, as returned by get_goals."
    ),
) -> GoalDetail:
    """Details of one of a user's savings goals. Read-only. Fails if the goal does not exist
    for this user.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - goal_id (str, UUID, required): ID of the goal.

    Output:
        - goal_id (str, UUID): ID of the goal.
        - goal_name (str): Name of the goal.
        - goal_description (str or null): What the goal is for; null if not set.
        - goal_target_amount (float): Amount to be saved.
        - goal_current_amount (float): Amount saved so far.
        - goal_remaining_amount (float): Target minus saved; negative when above the
          target.
        - goal_percentage (float): Percentage of the target saved.
        - is_goal_reached (bool): True when the goal is reached.
        - goal_start_date (str): Month the goal was started, YYYY-MM; null if not recorded.
        - goal_target_date (str): Month to reach the goal by, YYYY-MM; null if not set.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "goal_id": "b2c3d4e5-1111-2222-3333-444455556666"
            }
        Output:
            {
                "goal_id": "b2c3d4e5-1111-2222-3333-444455556666",
                "goal_name": "Emergency Fund",
                "goal_description": "Six months of expenses",
                "goal_target_amount": 6000.0,
                "goal_current_amount": 1500.0,
                "goal_remaining_amount": 4500.0,
                "goal_percentage": 25.0,
                "is_goal_reached": false,
                "goal_start_date": "2027-01",
                "goal_target_date": "2027-12"
            }
    """
    try:
        response = _goal_domain.get_goal_by_id(
            user_id=user_id,
            goal_id=goal_id,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool get_goal_by_id: {str(e)}")
        raise


def create_goal(
    user_id: UUID = Field(..., description="ID of the user."),
    goal_name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Name of the goal, 1-255 characters, e.g. 'Emergency Fund'.",
    ),
    goal_target_amount: int = Field(
        ...,
        ge=1,
        description="Amount to save, a whole number of 1 or more.",
    ),
    goal_description: Optional[str] = Field(
        None,
        max_length=255,
        description="What the goal is for, up to 255 characters.",
    ),
    goal_target_date: Optional[str] = Field(
        None,
        pattern=MONTH_PATTERN,
        description="Month to reach the goal by, YYYY-MM, not before the current month.",
    ),
) -> CreateGoalResponse:
    """Creates a savings goal with nothing saved, started in the current month. Goal names are unique per user, ignoring
    case and spaces. The name a goal was created with stays taken after it is renamed,
    until the goal is deleted.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - goal_name (str, required): Name of the goal, 1-255 characters.
        - goal_target_amount (int, required): Amount to save, a whole number of 1 or more.
        - goal_description (str, optional): What the goal is for, up to 255 characters.
        - goal_target_date (str, optional): Month to reach the goal by, YYYY-MM, not
          before the current month.

    Output:
        - status (str): "success", or "Goal already exists" when nothing was created.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "goal_name": "Vacation",
                "goal_description": "Trip to Japan",
                "goal_target_amount": 4000,
                "goal_target_date": "2027-06"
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
            goal_target_date=goal_target_date,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool create_goal: {str(e)}")
        raise


def delete_goal(
    user_id: UUID = Field(..., description="ID of the user who owns the goal."),
    goal_id: UUID = Field(
        ..., description="ID of the goal to delete, as returned by get_goals."
    ),
) -> DeleteGoalResponse:
    """Permanently deletes a savings goal, including its saved total. This cannot be undone.
    Fails if the goal does not exist for this user.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - goal_id (str, UUID, required): ID of the goal.

    Output:
        - status (str): "success" when the goal was deleted.
        - goal_id (str, UUID): ID of the deleted goal.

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
        ..., description="ID of the goal to edit, as returned by get_goals."
    ),
    goal_name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="New name, 1-255 characters. Omit to keep the current name.",
    ),
    goal_description: Optional[str] = Field(
        None,
        max_length=255,
        description="New description, up to 255 characters; empty text clears it. Omit to keep the current one.",
    ),
    goal_target_amount: Optional[int] = Field(
        None,
        ge=1,
        description="New target amount, a whole number of 1 or more. Omit to keep the current target.",
    ),
    goal_current_amount: Optional[int] = Field(
        None,
        ge=0,
        description=(
            "New total saved amount, a whole number of 0 or more; replaces the "
            "existing value. Omit to keep the current amount."
        ),
    ),
    goal_target_date: Optional[str] = Field(
        None,
        pattern=MONTH_PATTERN,
        description="New target month, YYYY-MM, not before the start month. Omit to keep the current one.",
    ),
) -> EditGoalResponse:
    """Changes the name, description, target amount, target month or saved amount of a
    savings goal. The start month cannot be changed. Only the fields provided are
    changed, and whether the goal is reached is recalculated. Fails if the goal does not
    exist for this user, if another goal already has the new name, ignoring case, or if
    the target month is before the start month.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - goal_id (str, UUID, required): ID of the goal.
        - goal_name (str, optional): New name, 1-255 characters. Omit to keep the
          current one.
        - goal_description (str, optional): New description, up to 255 characters; empty
          text clears it. Omit to keep the current one.
        - goal_target_amount (int, optional): New target, a whole number of 1 or more. Omit
          to keep the current one.
        - goal_current_amount (int, optional): New saved total, a whole number of 0 or more.
          Replaces the current amount; omit to keep it.
        - goal_target_date (str, optional): New target month, YYYY-MM, not before the
          start month. Omit to keep the current one.

    Output:
        - status (str): "success" when the goal was changed.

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
            goal_target_date=goal_target_date,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool edit_goal: {str(e)}")
        raise


def add_amount_to_goal(
    user_id: UUID = Field(..., description="ID of the user who owns the goal."),
    goal_id: UUID = Field(
        ..., description="ID of the goal, as returned by get_goals."
    ),
    amount_to_add: int = Field(
        ...,
        ge=0,
        description="Amount to add to the saved total, a whole number of 0 or more.",
    ),
) -> AddAmountToGoalResponse:
    """Adds a contribution to the saved total of a savings goal; the total may go above the
    target. Only the stored records are updated, no money is moved. Each call adds again.
    Fails if the goal does not exist for this user, or if the saved total would exceed
    the largest supported amount.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - goal_id (str, UUID, required): ID of the goal.
        - amount_to_add (int, required): Amount to add, a whole number of 0 or more.

    Output:
        - status (str): "success" when the amount was added.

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
        get_goals,
        title="Get Goals",
        annotations=ToolAnnotations(
            title="Get Goals",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        get_goal_by_id,
        title="Get Goal By ID",
        annotations=ToolAnnotations(
            title="Get Goal By ID",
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
