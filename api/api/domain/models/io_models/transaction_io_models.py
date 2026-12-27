from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, List, Union, Any

class GetTransactionRequest(BaseModel):
    page_number: Optional[int] = Field(None, ge=1, description="Page to return, default 1")
    page_size: Optional[int] = Field(None, ge=1, description="Number of items per page, default 10")
    from_date: Optional[str] = Field(None, description="Filter transactions from this date (YYYY-MM-DD)")
    to_date: Optional[str] = Field(None, description="Filter transactions up to this date (YYYY-MM-DD)")
    budget_id: Optional[str] = Field(None, description="Filter transactions by budget ID")

class GetTransactionPayload(BaseModel):
    user_id: str
    page_number: Optional[int] = Field(None, ge=1, description="Page to return, default 1")
    page_size: Optional[int] = Field(None, ge=1, description="Number of items per page, default 10")
    from_date: Optional[str] = Field(None, description="Filter transactions from this date (YYYY-MM-DD)")
    to_date: Optional[str] = Field(None, description="Filter transactions up to this date (YYYY-MM-DD)")
    budget_id: Optional[str] = Field(None, description="Filter transactions by budget ID")

class GetTransactionDBRequest(BaseModel):
    user_id: str
    filters: Optional[dict] = Field(None, description="Filters to apply to the transaction query")
    limit: Optional[int] = Field(None, ge=1, description="Limit the number of transactions returned")
    offset: Optional[int] = Field(None, ge=0, description="Offset for pagination")


class TransactionDetail(BaseModel):
    transaction_id: str = Field(..., description="Unique identifier for the transaction")
    budget_name: str = Field(..., description="Name of the category")
    transaction_type: str = Field(..., description="ID of the transaction type")
    transaction_info: str = Field(..., description="Information about the transaction")
    transaction_amount: float = Field(..., description="Amount of the transaction")
    transaction_date: str = Field(..., description="Date of the transaction")


class GetTransactionDBResponse(BaseModel):
    transactions: List[TransactionDetail] = Field([], description="List of transactions")


class GetTransactionResponse(BaseModel):
    transactions: List[TransactionDetail] = Field([], description="List of transactions")
    has_more: bool = Field(False, description="Indicates if there are more transactions available")


class CreateTransactionRequest(BaseModel):
    budget_id: Optional[str] = Field(
        None,
        description="ID of the budget this transaction belongs to",
        examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"],
    )
    transaction_type: str = Field(
        ...,
        description="Type of transaction: 'income' or 'expense'",
        examples=["expense"],
    )
    transaction_info: str = Field(
        ...,
        description="Short note on what the transaction was for",
        examples=["Weekly vegetables"],
    )
    transaction_amount: float = Field(
        ...,
        description="Amount of the transaction, as a whole amount",
        examples=[450],
    )
    transaction_date: str = Field(
        ...,
        description="Date of the transaction, in YYYY-MM-DD format",
        examples=["2026-12-26"],
    )
    

class CreateTransactionPayload(BaseModel):
    user_id: str = Field(..., description="ID of the user creating the transaction")
    budget_id: Optional[str] = Field(None, description="ID of the budget for the transaction")
    transaction_type: str = Field(..., description="ID of the transaction type")
    transaction_info: str = Field(..., description="Information about the transaction")
    transaction_amount: float = Field(..., description="Amount of the transaction")
    transaction_date: str = Field(..., description="Date of the transaction")


class CreateTransactionDBRequest(BaseModel):
    user_id: str = Field(..., description="ID of the user creating the transaction")
    transaction_id: str = Field(..., description="Unique identifier for the transaction")
    budget_id: Optional[str] = Field(None, description="ID of the budget for the transaction")
    transaction_type: str = Field(..., description="ID of the transaction type")
    transaction_info: str = Field(..., description="Information about the transaction")
    transaction_amount: float = Field(..., description="Amount of the transaction")
    transaction_date: str = Field(..., description="Date of the transaction")


class CreateTransactionResponse(BaseModel):
    message: str = Field(..., description="Status of the creation operation")
    transaction_id: str = Field(..., description="Unique identifier of the created transaction")