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
    EditTransactionResponse,
    DeleteTransactionResponse,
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


def edit_transaction(
    user_id: UUID = Field(..., description="ID of the user who owns the transaction."),
    transaction_id: UUID = Field(
        ..., description="ID of the transaction to edit, as returned by get_transactions."
    ),
    budget_id: Optional[UUID] = Field(
        None,
        description="ID of the new budget, as returned by get_budgets. Omit to keep the current one.",
    ),
    transaction_type: Optional[TransactionType] = Field(
        None,
        description="New type, 'expense' or 'income'. Omit to keep the current one.",
    ),
    transaction_info: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="New description, 1-255 characters. Omit to keep the current one.",
    ),
    transaction_amount: Optional[int] = Field(
        None,
        ge=1,
        description="New amount, a whole number of 1 or more. Omit to keep the current one.",
    ),
    transaction_date: Optional[str] = Field(
        None,
        pattern=DATE_PATTERN,
        description="New date, 'YYYY-MM-DD'. Omit to keep the current one.",
    ),
) -> EditTransactionResponse:
    """Changes the budget, type, description, amount or date of a transaction. Only the
    fields provided are changed. The spent totals and limit flags of the budgets involved
    are updated to match: an expense counts towards its budget, income does not. A
    transaction can be moved to another budget but not taken out of one. Fails if the
    transaction or the budget does not exist for this user, if an expense would have no
    budget, or if another request changed the transaction at the same moment.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - transaction_id (str, UUID, required): ID of the transaction.
        - budget_id (str, UUID, optional): ID of the new budget. Omit to keep the current
          one.
        - transaction_type (str, optional): "expense" or "income". Omit to keep the
          current one.
        - transaction_info (str, optional): New description, 1-255 characters. Omit to
          keep the current one.
        - transaction_amount (int, optional): New amount, a whole number of 1 or more.
          Omit to keep the current one.
        - transaction_date (str, optional): New date, 'YYYY-MM-DD'. Omit to keep the
          current one.

    Output:
        - transaction_id (str, UUID): ID of the edited transaction.
        - message (str): Confirmation that the transaction was updated.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "transaction_id": "c3d4e5f6-7777-8888-9999-aaaabbbbcccc",
                "transaction_amount": 95
            }
        Output:
            {
                "transaction_id": "c3d4e5f6-7777-8888-9999-aaaabbbbcccc",
                "message": "Transaction updated successfully"
            }
    """
    try:
        response = _transaction_domain.edit_transaction(
            user_id=user_id,
            transaction_id=transaction_id,
            budget_id=budget_id,
            transaction_type=transaction_type,
            transaction_info=transaction_info,
            transaction_amount=transaction_amount,
            transaction_date=transaction_date,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool edit_transaction: {str(e)}")
        raise


def delete_transaction(
    user_id: UUID = Field(..., description="ID of the user who owns the transaction."),
    transaction_id: UUID = Field(
        ..., description="ID of the transaction to delete, as returned by get_transactions."
    ),
) -> DeleteTransactionResponse:
    """Permanently deletes a transaction. This cannot be undone. An expense is taken off its
    budget's spent total and the budget's limit flags are updated; deleting income does not
    change the budget. Fails if the transaction does not exist for this user, or if another
    request changed it at the same moment.

    Input:
        - user_id (str, UUID, required): ID of the user.
        - transaction_id (str, UUID, required): ID of the transaction.

    Output:
        - transaction_id (str, UUID): ID of the deleted transaction.
        - message (str): Confirmation that the transaction was deleted.

    Example:
        Input:
            {
                "user_id": "4f1c2a8e-1234-4abc-9def-0123456789ab",
                "transaction_id": "c3d4e5f6-7777-8888-9999-aaaabbbbcccc"
            }
        Output:
            {
                "transaction_id": "c3d4e5f6-7777-8888-9999-aaaabbbbcccc",
                "message": "Transaction deleted successfully"
            }
    """
    try:
        response = _transaction_domain.delete_transaction(
            user_id=user_id,
            transaction_id=transaction_id,
        )
        return response
    except Exception as e:
        logger.error(f"Error in tool delete_transaction: {str(e)}")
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
    mcp.tool(
        edit_transaction,
        title="Edit Transaction",
        annotations=ToolAnnotations(
            title="Edit Transaction",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    mcp.tool(
        delete_transaction,
        title="Delete Transaction",
        annotations=ToolAnnotations(
            title="Delete Transaction",
            readOnlyHint=False,
            destructiveHint=True,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
