from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID

class TransactionType(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"


class TransactionItem(BaseModel):
    transaction_id: Optional[UUID] = Field(None, description="Unique identifier of the transaction.")
    budget_id: Optional[UUID] = Field(None, description="ID of the budget associated with the transaction; null for income recorded without a budget.")
    budget_name: Optional[str] = Field(None, description="Name of the budget associated with the transaction; null for income recorded without a budget.")
    transaction_type: Optional[TransactionType] = Field(None, description="Type of the transaction (e.g., 'expense', 'income').")
    transaction_info: Optional[str] = Field(None, max_length=255, description="Additional information about the transaction.")
    transaction_amount: Optional[float] = Field(None, description="Amount of the transaction.")
    transaction_date: Optional[str] = Field(None, description="Date of the transaction in 'YYYY-MM-DD' format.")


class GetTransactionsResponse(BaseModel):
    transactions: Optional[List[TransactionItem]] = Field(None, description="List of transaction objects.")
    has_more: Optional[bool] = Field(None, description="Indicates if there are more transactions available.")


class CreateTransactionResponse(BaseModel):
    transaction_id: Optional[UUID] = Field(None, description="Unique identifier of the created transaction.")
    message: Optional[str] = Field(None, description="Message indicating success or failure of the transaction creation.")


class EditTransactionResponse(BaseModel):
    transaction_id: Optional[UUID] = Field(None, description="Unique identifier of the edited transaction.")
    message: Optional[str] = Field(None, description="Confirmation message indicating the transaction has been updated.")


class DeleteTransactionResponse(BaseModel):
    transaction_id: Optional[UUID] = Field(None, description="Unique identifier of the deleted transaction.")
    message: Optional[str] = Field(None, description="Confirmation message indicating the transaction has been deleted.")


class GetTransactionsRequest(BaseModel):
    page_number: Optional[int] = Field(None, ge=1, description="Page to return, default 1")
    page_size: Optional[int] = Field(None, ge=1, description="Number of items per page, default 10")
    from_date: Optional[str] = Field(None, description="Filter from date (YYYY-MM-DD)")
    to_date: Optional[str] = Field(None, description="Filter to date (YYYY-MM-DD)")
    budget_id: Optional[UUID] = Field(None, description="Filter by budget ID")
    transaction_type: Optional[TransactionType] = Field(None, description="Filter by type of transaction")
