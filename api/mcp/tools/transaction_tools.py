from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field
from typing import Optional
from uuid import UUID

from constants import DATE_PATTERN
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
    page_number: int = Field(
        1,
        ge=1,
        description="Page to return, default 1.",
    ),
    page_size: int = Field(
        10,
        gt=0,
        le=100,
        description="Number of transactions per page (1-100), default 10.",
    ),
    from_date: Optional[str] = Field(
        None,
        pattern=DATE_PATTERN,
        description="Earliest transaction date to include, 'YYYY-MM-DD' (inclusive). Omit for no lower bound.",
    ),
    to_date: Optional[str] = Field(
        None,
        pattern=DATE_PATTERN,
        description="Latest transaction date to include, 'YYYY-MM-DD' (inclusive). Omit for no upper bound.",
    ),
    budget_id: Optional[UUID] = Field(
        None,
        description="Only include transactions in this budget. Omit for all budgets.",
    ),
    transaction_type: Optional[TransactionType] = Field(
        None,
        description="Only include 'expense' or 'income' transactions. Omit for both.",
    ),
) -> GetTransactionsResponse:
    """List of a user's expenses and income, newest first, optionally narrowed by date range,
    budget and type. Income recorded without a budget is included unless filtering by budget.
    The list is empty when from_date is after to_date or the budget does not exist for
    this user. Read-only.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - page_number (int, optional): Page to return, 1 or more. Default 1.
        - page_size (int, optional): Number of transactions per page, 1-100. Default 10.
        - from_date (str, optional): Earliest date to include, 'YYYY-MM-DD'. Omit for no
          lower bound.
        - to_date (str, optional): Latest date to include, 'YYYY-MM-DD'. Omit for no
          upper bound.
        - budget_id (str, UUID, optional): Include only this budget's transactions. Omit
          for all budgets.
        - transaction_type (str, optional): "expense" or "income". Omit for both.

    Output:
        - transactions (list): One entry for each transaction on the page.
            - transaction_id (str, UUID): ID of the transaction.
            - budget_id (str or null, UUID): ID of its budget. Null for income recorded
              without a budget.
            - budget_name (str or null): Name of its budget. Null for income recorded
              without a budget.
            - transaction_type (str): "expense" or "income".
            - transaction_info (str): Description of the transaction.
            - transaction_amount (float): Amount.
            - transaction_date (str): Date, in 'YYYY-MM-DD' format.
        - has_more (bool): True when more transactions exist on the next page.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "from_date": "2026-05-01",
                "to_date": "2026-05-31",
                "transaction_type": "expense",
                "page_size": 1
            }
        Output:
            {
                "transactions": [
                    {
                        "transaction_id": "c3d4e5f6-7777-8888-9999-aaaabbbbcccc",
                        "budget_id": "a1b2c3d4-1111-2222-3333-444455556666",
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
            page_number=page_number,
            page_size=page_size,
            from_date=from_date,
            to_date=to_date,
            budget_id=budget_id,
            transaction_type=transaction_type,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool get_transactions: {str(e)}")
        raise


def create_transaction(
    user_id: UUID = Field(..., description="ID of the user."),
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
    transaction_amount: int = Field(
        ...,
        ge=1,
        description="Transaction amount, a whole number of 1 or more.",
    ),
    transaction_date: str = Field(
        ...,
        pattern=DATE_PATTERN,
        description="Date the transaction happened, 'YYYY-MM-DD'.",
    ),
    budget_id: Optional[UUID] = Field(
        None,
        description="ID of the budget to record the transaction under, as returned by get_budgets. Required for an expense, optional for income.",
    ),
) -> CreateTransactionResponse:
    """Records an expense in a budget, or income with or without a budget. An expense also
    adds to the budget's spent total and updates its limit flags; income does not change
    the budget. The date is not checked against the budget's month: an expense counts
    towards the budget whatever its date. No payment is made. Each call creates a new
    entry. Fails if an expense has no budget, or if the budget does not exist for this
    user.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - transaction_type (str, required): "expense" or "income".
        - transaction_info (str, required): Description, 1-255 characters.
        - transaction_amount (int, required): Amount, a whole number of 1 or more.
        - transaction_date (str, required): Date of the transaction, 'YYYY-MM-DD'.
        - budget_id (str, UUID): ID of the budget. Required for an expense, optional for
          income.

    Output:
        - transaction_id (str, UUID): ID of the new transaction.
        - message (str): Confirmation that the transaction was created.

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
