from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field
from typing import Optional
from uuid import UUID

from constants import MONTH_PATTERN
from domain.budget_domain import BudgetDomain
from models.budget_models import (
    GetBudgetOverviewResponse,
    GetBudgetsResponse,
    BudgetDetail,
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
        ...,
        pattern=MONTH_PATTERN,
        description="Month to summarize, in 'YYYY-MM' format (e.g. '2026-05').",
    ),
) -> GetBudgetOverviewResponse:
    """Summary of all of a user's budgets for one month. Read-only.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - budget_month (str, required): Month to summarize, in 'YYYY-MM' format.

    Output:
        - budget_total_budget (float): Sum of all budget limits.
        - budget_total_spent (float): Total amount spent.
        - budget_near_limit_count (int): Budgets at 90% or more of their limit but not
          over it.
        - budget_over_limit_count (int): Budgets over their limit.
        - budget_remaining_amount (float or null): Total limit minus total spent. Null
          when the month has no budgets.
        - budget_percentage_spent (float or null): Percentage of the total limit spent.
          Null when the month has no budgets or the total limit is 0.
        - budget_date (str): The month, in 'YYYY-MM' format.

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


def get_budgets(
    user_id: UUID = Field(..., description="ID of the user."),
    budget_month: str = Field(
        ...,
        pattern=MONTH_PATTERN,
        description="Month to list budgets for, in 'YYYY-MM' format.",
    ),
    page_number: int = Field(
        1,
        ge=1,
        description="Page to return, default 1.",
    ),
    page_size: int = Field(
        10,
        gt=0,
        le=100,
        description="Number of budgets per page (1-100), default 10.",
    ),
) -> GetBudgetsResponse:
    """List of a user's budgets for one month, sorted by name. Read-only.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - budget_month (str, required): Month to list, in 'YYYY-MM' format.
        - page_number (int, optional): Page to return, 1 or more. Default 1.
        - page_size (int, optional): Number of budgets per page, 1-100. Default 10.

    Output:
        - budgets (list): One entry for each budget on the page.
            - budget_id (str, UUID): ID of the budget.
            - budget_name (str): Name of the budget.
        - has_more (bool): True when more budgets exist on the next page.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "budget_month": "2026-05",
                "page_size": 1
            }
        Output:
            {
                "budgets": [
                    {
                        "budget_id": "a1b2c3d4-1111-2222-3333-444455556666",
                        "budget_name": "Groceries"
                    }
                ],
                "has_more": true
            }
    """
    try:
        response = _budget_domain.get_budgets(
            user_id=user_id,
            budget_month=budget_month,
            page_number=page_number,
            page_size=page_size,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool get_budgets: {str(e)}")
        raise


def get_budget_by_id(
    user_id: UUID = Field(..., description="ID of the user."),
    budget_id: UUID = Field(
        ..., description="ID of the budget, as returned by get_budgets."
    ),
) -> BudgetDetail:
    """Details of one of a user's budgets. Read-only. Fails if the budget does not exist for
    this user.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - budget_id (str, UUID, required): ID of the budget.

    Output:
        - budget_id (str, UUID): ID of the budget.
        - budget_name (str): Name of the budget.
        - budget_allocated_amount (float): Spending limit of the budget.
        - budget_spent_amount (float): Amount spent so far.
        - budget_allocated_month (str): Month of the budget, in 'YYYY-MM' format.
        - budget_remaining_amount (float): Limit minus spent; negative when overspent.
        - is_limit_reached (bool): True when at least 90% of the limit is spent.
        - is_over_limit (bool): True when the budget is over its limit.
        - budget_percentage_spent (float or null): Percentage of the limit spent. Null
          when the limit is 0.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "budget_id": "a1b2c3d4-1111-2222-3333-444455556666"
            }
        Output:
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
    """
    try:
        response = _budget_domain.get_budget_by_id(
            user_id=user_id,
            budget_id=budget_id,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool get_budget_by_id: {str(e)}")
        raise


def edit_budget_limit(
    user_id: UUID = Field(..., description="ID of the user who owns the budget."),
    budget_id: UUID = Field(
        ..., description="ID of the budget to change, as returned by get_budgets."
    ),
    new_budget_limit: int = Field(
        ...,
        ge=0,
        description="New spending limit, a whole number of 0 or more.",
    ),
) -> EditBudgetLimitResponse:
    """Changes the spending limit of a budget and recalculates its near-limit and over-limit
    flags. The amount already spent is not changed. Fails if the budget does not exist
    for this user.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - budget_id (str, UUID, required): ID of the budget.
        - new_budget_limit (int, required): New limit, a whole number of 0 or more.

    Output:
        - message (str): Confirmation that the limit was updated.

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
        ..., description="ID of the budget to delete, as returned by get_budgets."
    ),
) -> DeleteBudgetResponse:
    """Permanently deletes a budget. This cannot be undone. Fails if the budget does not
    exist for this user, or if any transaction is recorded in it.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - budget_id (str, UUID, required): ID of the budget.

    Output:
        - message (str): Confirmation that the budget was deleted.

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
    budget_limit: int = Field(
        ...,
        ge=0,
        description="Spending limit for the month, a whole number of 0 or more.",
    ),
    budget_name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Name of the budget, 1-255 characters, e.g. 'Groceries'.",
    ),
    budget_month: str = Field(
        ...,
        pattern=MONTH_PATTERN,
        description="Month the budget applies to, in 'YYYY-MM' format.",
    ),
    description: Optional[str] = Field(
        None,
        max_length=255,
        description="What the budget covers, up to 255 characters.",
    ),
) -> CreateBudgetResponse:
    """Creates a monthly budget with nothing spent. A user can have only one budget with a
    given name per month, ignoring case and surrounding spaces; creating a duplicate
    fails.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - budget_limit (int, required): Spending limit, a whole number of 0 or more.
        - budget_name (str, required): Name of the budget, 1-255 characters. Surrounding
          spaces are removed.
        - budget_month (str, required): Month of the budget, in 'YYYY-MM' format.
        - description (str, optional): What the budget covers, up to 255 characters. It is
          not returned by any tool.

    Output:
        - message (str): Confirmation that the budget was created.
        - budget_id (str, UUID): ID of the new budget.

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
        get_budgets,
        title="Get Budgets",
        annotations=ToolAnnotations(
            title="Get Budgets",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        get_budget_by_id,
        title="Get Budget By ID",
        annotations=ToolAnnotations(
            title="Get Budget By ID",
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
