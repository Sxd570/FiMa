from enum import Enum
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from typing import Optional, List, Union, Any
from constants import LimitConstants, TransactionType
from domain.models.io_models.field_types import NAME_PATTERN, DATE_PATTERN, check_calendar_date, reject_boolean

class GetTransactionPayload(BaseModel):
    user_id: str
    page_number: Optional[int] = Field(None, ge=1, description="Page to return, default 1")
    page_size: Optional[int] = Field(None, ge=1, description="Number of items per page, default 10")
    from_date: Optional[str] = Field(None, description="Filter transactions from this date (YYYY-MM-DD)")
    to_date: Optional[str] = Field(None, description="Filter transactions up to this date (YYYY-MM-DD)")
    budget_id: Optional[str] = Field(None, description="Filter transactions by budget ID")
    transaction_type: Optional[str] = Field(None, description="Filter transactions by type")

class GetTransactionDBRequest(BaseModel):
    user_id: str
    filters: Optional[dict] = Field(None, description="Filters to apply to the transaction query")
    limit: Optional[int] = Field(None, ge=1, description="Limit the number of transactions returned")
    offset: Optional[int] = Field(None, ge=0, description="Offset for pagination")


class TransactionDetail(BaseModel):
    transaction_id: str = Field(..., description="Unique identifier for the transaction")
    budget_id: Optional[str] = Field(None, description="ID of the budget; empty for income without a budget")
    budget_name: Optional[str] = Field(None, description="Name of the category; empty for income without a budget")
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
    # Names are saved without the spaces around them, and cannot be only spaces
    model_config = ConfigDict(str_strip_whitespace=True)

    budget_id: Optional[UUID] = Field(
        None,
        description="ID of the budget this transaction belongs to; required for an expense",
        examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"],
    )
    transaction_type: TransactionType = Field(
        ...,
        description="Type of transaction: 'income' or 'expense'",
        examples=["expense"],
    )
    transaction_info: str = Field(
        ...,
        description="Short note on what the transaction was for",
        examples=["Weekly vegetables"],
        min_length=1,
        max_length=LimitConstants.KEY_MAX_TEXT_LENGTH.value,
        pattern=NAME_PATTERN,
    )
    transaction_amount: int = Field(
        ...,
        description="Amount of the transaction, as a whole amount",
        examples=[450],
        gt=0,
        le=LimitConstants.KEY_MAX_AMOUNT.value,
    )
    transaction_date: str = Field(
        ...,
        description="Date of the transaction, in YYYY-MM-DD format",
        examples=["2026-12-26"],
        pattern=DATE_PATTERN,
    )

    @field_validator("transaction_amount", mode="before")
    @classmethod
    def amount_is_not_boolean(cls, value):
        return reject_boolean(value)

    @field_validator("transaction_date")
    @classmethod
    def date_exists(cls, value):
        return check_calendar_date(value)

    @model_validator(mode="after")
    def expense_needs_budget(self):
        if self.transaction_type == TransactionType.EXPENSE and not self.budget_id:
            raise ValueError("budget_id is required for an expense")
        return self
    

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

class UpdateTransactionRequest(BaseModel):
    # Names are saved without the spaces around them, and cannot be only spaces
    model_config = ConfigDict(str_strip_whitespace=True)

    budget_id: Optional[UUID] = Field(
        None,
        description="New budget; leave out to keep the current one. An expense must have a budget",
        examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"],
    )
    transaction_type: Optional[TransactionType] = Field(
        None,
        description="New type: 'income' or 'expense'; leave out to keep the current one",
        examples=["expense"],
    )
    transaction_info: Optional[str] = Field(
        None,
        description="New note; leave out to keep the current one",
        examples=["Weekly vegetables and fruit"],
        min_length=1,
        max_length=LimitConstants.KEY_MAX_TEXT_LENGTH.value,
        pattern=NAME_PATTERN,
    )
    transaction_amount: Optional[int] = Field(
        None,
        description="New amount, as a whole amount; leave out to keep the current one",
        examples=[500],
        gt=0,
        le=LimitConstants.KEY_MAX_AMOUNT.value,
    )
    transaction_date: Optional[str] = Field(
        None,
        description="New date, in YYYY-MM-DD format; leave out to keep the current one",
        examples=["2026-12-27"],
        pattern=DATE_PATTERN,
    )

    @field_validator("transaction_amount", mode="before")
    @classmethod
    def amount_is_not_boolean(cls, value):
        return reject_boolean(value)

    @field_validator("transaction_date")
    @classmethod
    def date_exists(cls, value):
        return check_calendar_date(value) if value is not None else value


class UpdateTransactionPayload(BaseModel):
    user_id: str = Field(..., description="ID of the user who owns the transaction")
    transaction_id: str = Field(..., description="ID of the transaction to update")
    budget_id: Optional[str] = Field(None, description="New budget of the transaction")
    transaction_type: Optional[str] = Field(None, description="New type of the transaction")
    transaction_info: Optional[str] = Field(None, description="New information about the transaction")
    transaction_amount: Optional[float] = Field(None, description="New amount of the transaction")
    transaction_date: Optional[str] = Field(None, description="New date of the transaction")


class DeleteTransactionPayload(BaseModel):
    user_id: str = Field(..., description="ID of the user who owns the transaction")
    transaction_id: str = Field(..., description="ID of the transaction to delete")


class GetTransactionByIdDBRequest(BaseModel):
    user_id: str = Field(..., description="ID of the user who owns the transaction")
    transaction_id: str = Field(..., description="ID of the transaction")


class BudgetAmountChange(BaseModel):
    budget_id: str = Field(..., description="ID of the budget to change")
    amount_to_add: float = Field(..., description="Amount to add to its spent total; negative to subtract")


class UpdateTransactionDBRequest(BaseModel):
    user_id: str = Field(..., description="ID of the user who owns the transaction")
    current_transaction: TransactionDetail = Field(..., description="The transaction the budget changes were worked out from")
    budget_id: Optional[str] = Field(None, description="New budget of the transaction")
    transaction_type: Optional[str] = Field(None, description="New type of the transaction")
    transaction_info: Optional[str] = Field(None, description="New information about the transaction")
    transaction_amount: Optional[float] = Field(None, description="New amount of the transaction")
    transaction_date: Optional[str] = Field(None, description="New date of the transaction")
    budget_changes: List[BudgetAmountChange] = Field([], description="Changes to the spent totals of budgets")


class DeleteTransactionDBRequest(BaseModel):
    user_id: str = Field(..., description="ID of the user who owns the transaction")
    current_transaction: TransactionDetail = Field(..., description="The transaction the budget changes were worked out from")
    budget_changes: List[BudgetAmountChange] = Field([], description="Changes to the spent totals of budgets")


class UpdateTransactionResponse(BaseModel):
    message: str = Field(..., description="Status of the update operation")
    transaction_id: str = Field(..., description="Unique identifier of the updated transaction")


class DeleteTransactionResponse(BaseModel):
    message: str = Field(..., description="Status of the delete operation")
    transaction_id: str = Field(..., description="Unique identifier of the deleted transaction")
