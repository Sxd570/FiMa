from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field
from typing import Optional
from uuid import UUID

from domain.transaction_domain import TransactionDomain
from models.transaction_models import (
    TransactionType,
    GetTransactionsResponse,
    CreateTransactionResponse,
)
from utils.logger import Logger


logger = Logger(__name__)
_transaction_domain = TransactionDomain()


def get_transactions(
    user_id: UUID = Field(..., description="ID of the user."),
    limit: int = Field(
        15,
        gt=0,
        le=100,
        description="Maximum number of transactions to return (1-100, default 15).",
    ),
    offset: int = Field(
        0,
        ge=0,
        description="Number of transactions to skip, for paging (default 0).",
    ),
    from_date: Optional[str] = Field(
        None,
        description="Earliest transaction date to include, 'YYYY-MM-DD' (inclusive). Omit for no lower bound.",
    ),
    to_date: Optional[str] = Field(
        None,
        description="Latest transaction date to include, 'YYYY-MM-DD' (inclusive). Omit for no upper bound.",
    ),
    budget_id: Optional[UUID] = Field(
        None,
        description="Only include transactions in this budget. Omit for all budgets.",
    ),
) -> GetTransactionsResponse:
    """List a user's recorded expenses and income, newest first. Read-only.

    Can be narrowed by date range and by budget. Each transaction includes
    its ID, budget name, type (expense or income), description, amount,
    and date. Only transactions linked to a budget are returned. has_more
    is true when more transactions match beyond this page.

    Use when the user asks about their spending, income, or transaction
    history.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "from_date": "2026-05-01",
                "to_date": "2026-05-31",
                "limit": 1
            }
        Output:
            {
                "transactions": [
                    {
                        "transaction_id": "c3d4e5f6-7777-8888-9999-aaaabbbbcccc",
                        "budget_name": "Groceries",
                        "transaction_type": "expense",
                        "transaction_info": "Weekly groceries",
                        "transaction_amount": 82.0,
                        "transaction_date": "2026-05-12"
                    }
                ],
                "has_more": true
            }
    """
    try:
        response = _transaction_domain.get_transactions(
            user_id=user_id,
            limit=limit,
            offset=offset,
            from_date=from_date,
            to_date=to_date,
            budget_id=budget_id,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool get_transactions: {str(e)}")
        raise


def create_transaction(
    user_id: UUID = Field(..., description="ID of the user."),
    budget_id: UUID = Field(
        ...,
        description="ID of the budget to record the transaction under, as returned by get_budget_details.",
    ),
    transaction_type: TransactionType = Field(
        ...,
        description="'expense' or 'income'.",
    ),
    transaction_info: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Short description of the transaction, 1-255 characters, e.g. 'Weekly groceries'.",
    ),
    transaction_amount: float = Field(
        ...,
        gt=1,
        description="Transaction amount; must be greater than 1. Stored as a whole number.",
    ),
    transaction_date: str = Field(
        ...,
        description="Date the transaction happened, 'YYYY-MM-DD'.",
    ),
) -> CreateTransactionResponse:
    """Record an expense or income entry in a user's budget.

    An expense also adds its amount to the budget's spent total and
    updates the budget's near-limit and over-limit flags. Income is
    recorded without changing the budget. This only updates the stored
    records; it does not make a payment or move any money. Each call
    creates a new entry, so repeating it records a duplicate. Returns
    the new transaction_id.

    Use only when the user asks to record a transaction.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "budget_id": "a1b2c3d4-1111-2222-3333-444455556666",
                "transaction_type": "expense",
                "transaction_info": "Weekly groceries",
                "transaction_amount": 82,
                "transaction_date": "2026-05-12"
            }
        Output:
            {
                "transaction_id": "c3d4e5f6-7777-8888-9999-aaaabbbbcccc",
                "message": "Transaction created successfully"
            }
    """
    try:
        response = _transaction_domain.create_transaction(
            user_id=user_id,
            budget_id=budget_id,
            transaction_type=transaction_type,
            transaction_info=transaction_info,
            transaction_amount=transaction_amount,
            transaction_date=transaction_date,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool create_transaction: {str(e)}")
        raise


def register_transaction_tools(mcp: FastMCP) -> None:
    """
    Register transaction tools on a FastMCP instance.
    """
    mcp.tool(
        get_transactions,
        title="Get Transactions",
        annotations=ToolAnnotations(
            title="Get Transactions",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        create_transaction,
        title="Create Transaction",
        annotations=ToolAnnotations(
            title="Create Transaction",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=False,
            openWorldHint=False,
        ),
    )
