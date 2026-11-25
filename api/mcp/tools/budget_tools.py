from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field
from uuid import UUID

from domain.budget_domain import BudgetDomain
from models.budget_models import (
    GetBudgetOverviewResponse,
    GetBudgetDetailsResponse,
    EditBudgetLimitResponse,
    DeleteBudgetResponse,
    CreateBudgetResponse,
)
from utils.logger import Logger


logger = Logger(__name__)
_budget_domain = BudgetDomain()


def get_budget_overview(
    user_id: UUID = Field(..., description="ID of the user."),
    budget_month: str = Field(
        ..., description="Month to summarize, in 'YYYY-MM' format (e.g. '2026-05')."
    ),
) -> GetBudgetOverviewResponse:
    """
    Summarize all of a user's budgets for one month. Read-only.

    Returns the total allocated, total spent, remaining amount, percentage
    spent, and how many budgets are near their limit (at least 90% spent)
    or over it. Remaining amount and percentage are null when the user has
    no budgets for that month.

    Use when the user asks how their budget is doing overall for a month.
    Does not list individual budgets.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "budget_month": "2026-05"
            }
        Output:
            {
                "budget_total_budget": 2000.0,
                "budget_total_spent": 1450.0,
                "budget_near_limit_count": 1,
                "budget_over_limit_count": 0,
                "budget_remaining_amount": 550.0,
                "budget_percentage_spent": 72.5,
                "budget_date": "2026-05"
            }
    """
    try:
        response = _budget_domain.get_budget_overview(
            user_id=user_id,
            budget_month=budget_month,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool get_budget_overview: {str(e)}")
        raise


def get_budget_details(
    user_id: UUID = Field(..., description="ID of the user."),
    budget_month: str = Field(
        ..., description="Month to list budgets for, in 'YYYY-MM' format."
    ),
    limit: int = Field(
        15,
        gt=0,
        le=100,
        description="Maximum number of budgets to return (1-100, default 15).",
    ),
    offset: int = Field(
        0,
        ge=0,
        description="Number of budgets to skip, for paging (default 0).",
    ),
) -> GetBudgetDetailsResponse:
    """List a user's individual budgets for one month. Read-only.

    Each budget includes its ID, name, allocated amount, spent amount,
    remaining amount (negative when overspent), percentage spent, and
    near-limit / over-limit flags. has_more is true when more budgets
    exist beyond this page.

    Use when the user asks about specific budgets by name, or when a
    budget_id is needed for another budget or transaction action.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "budget_month": "2026-05",
                "limit": 1
            }
        Output:
            {
                "budget_details": [
                    {
                        "budget_id": "a1b2c3d4-1111-2222-3333-444455556666",
                        "budget_name": "Groceries",
                        "budget_allocated_amount": 500.0,
                        "budget_spent_amount": 425.0,
                        "budget_allocated_month": "2026-05",
                        "budget_remaining_amount": 75.0,
                        "is_limit_reached": false,
                        "is_over_limit": false,
                        "budget_percentage_spent": 85.0
                    }
                ],
                "has_more": true
            }
    """
    try:
        response = _budget_domain.get_budget_details(
            user_id=user_id,
            budget_month=budget_month,
            limit=limit,
            offset=offset,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool get_budget_details: {str(e)}")
        raise


def edit_budget_limit(
    user_id: UUID = Field(..., description="ID of the user who owns the budget."),
    budget_id: UUID = Field(
        ..., description="ID of the budget to change, as returned by get_budget_details."
    ),
    new_budget_limit: float = Field(
        ...,
        gt=1,
        description="New spending limit; must be greater than 1. Stored as a whole number.",
    ),
) -> EditBudgetLimitResponse:
    """Set a new spending limit on one of a user's existing budgets.

    Replaces the budget's allocated amount and recalculates its
    near-limit and over-limit flags. The amount already spent is not
    changed. Fails if the budget does not exist for this user.

    Use only when the user asks to change a budget's limit.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "budget_id": "a1b2c3d4-1111-2222-3333-444455556666",
                "new_budget_limit": 600
            }
        Output:
            {
                "message": "Budget limit updated successfully."
            }
    """
    try:
        response = _budget_domain.edit_budget_limit(
            user_id=user_id,
            budget_id=budget_id,
            new_budget_limit=new_budget_limit,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool edit_budget_limit: {str(e)}")
        raise


def delete_budget(
    user_id: UUID = Field(..., description="ID of the user who owns the budget."),
    budget_id: UUID = Field(
        ..., description="ID of the budget to delete, as returned by get_budget_details."
    ),
) -> DeleteBudgetResponse:
    """Permanently delete one of a user's budgets.

    Removes the budget record. This cannot be undone. Fails if the budget
    does not exist for this user.

    Use only when the user asks to delete a specific budget.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "budget_id": "a1b2c3d4-1111-2222-3333-444455556666"
            }
        Output:
            {
                "message": "Budget deleted successfully."
            }
    """
    try:
        response = _budget_domain.delete_budget(
            user_id=user_id,
            budget_id=budget_id,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool delete_budget: {str(e)}")
        raise


def create_budget(
    user_id: UUID = Field(..., description="ID of the user."),
    budget_limit: float = Field(
        ...,
        gt=1,
        description="Spending limit for the month; must be greater than 1. Stored as a whole number.",
    ),
    budget_name: str = Field(..., description="Name of the budget, e.g. 'Groceries'."),
    budget_month: str = Field(
        ..., description="Month the budget applies to, in 'YYYY-MM' format."
    ),
    description: str = Field(..., description="Short description of what the budget covers."),
) -> CreateBudgetResponse:
    """Create a new monthly budget for a user.

    The budget starts with nothing spent. A user can have only one budget
    with a given name per month; creating a duplicate fails. Returns the
    new budget_id.

    Use only when the user asks to create a budget.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "budget_limit": 500,
                "budget_name": "Groceries",
                "budget_month": "2026-05",
                "description": "Food and household shopping"
            }
        Output:
            {
                "message": "Budget created successfully.",
                "budget_id": "a1b2c3d4-1111-2222-3333-444455556666"
            }
    """
    try:
        response = _budget_domain.create_budget(
            user_id=user_id,
            budget_limit=budget_limit,
            budget_name=budget_name,
            budget_month=budget_month,
            description=description,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool create_budget: {str(e)}")
        raise


def register_budget_tools(mcp: FastMCP) -> None:
    """
    Register budget tools on a FastMCP instance.
    """
    mcp.tool(
        get_budget_overview,
        title="Get Budget Overview",
        annotations=ToolAnnotations(
            title="Get Budget Overview",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        get_budget_details,
        title="Get Budget Details",
        annotations=ToolAnnotations(
            title="Get Budget Details",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        edit_budget_limit,
        title="Edit Budget Limit",
        annotations=ToolAnnotations(
            title="Edit Budget Limit",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        delete_budget,
        title="Delete Budget",
        annotations=ToolAnnotations(
            title="Delete Budget",
            readOnlyHint=False,
            destructiveHint=True,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        create_budget,
        title="Create Budget",
        annotations=ToolAnnotations(
            title="Create Budget",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=False,
            openWorldHint=False,
        ),
    )
