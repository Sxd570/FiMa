from uuid import UUID
from fastapi import APIRouter, Body, Query, Depends, Path
from api_definitions.dependencies import get_user_id
from constants import LimitConstants, TransactionType
from domain.models.io_models.field_types import DATE_PATTERN
from shared.logger import Logger
from typing import Optional
from domain.use_cases.transaction import TransactionUseCase
from domain.models.io_models.transaction_io_models import (
    GetTransactionPayload,
    CreateTransactionRequest,
    CreateTransactionPayload,
    GetTransactionResponse,
    CreateTransactionResponse,
    UpdateTransactionRequest,
    UpdateTransactionPayload,
    UpdateTransactionResponse,
    DeleteTransactionPayload,
    DeleteTransactionResponse
)
from domain.exceptions import TransactionNotFoundException

router = APIRouter()
logger = Logger(__name__)


@router.get(
    "/transaction",
    response_model=GetTransactionResponse,
    description="List the transactions."
)
def get_transactions(
    user_id: str = Depends(get_user_id),
    page_number: Optional[int] = Query(1, ge=1, le=LimitConstants.KEY_MAX_PAGE_NUMBER.value, description="Page to return, default 1", examples=[1]),
    page_size: Optional[int] = Query(10, ge=1, le=LimitConstants.KEY_MAX_PAGE_SIZE.value, description="Number of items per page, default 10", examples=[10]),
    from_date: Optional[str] = Query(None, pattern=DATE_PATTERN, description="Filter from date (YYYY-MM-DD)", examples=["2026-12-01"]),
    to_date: Optional[str] = Query(None, pattern=DATE_PATTERN, description="Filter to date (YYYY-MM-DD)", examples=["2026-12-31"]),
    budget_id: Optional[UUID] = Query(None, description="Filter by budget ID", examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"]),
    transaction_type: Optional[TransactionType] = Query(None, description="Filter by type of transaction: 'income' or 'expense'", examples=["expense"])
) -> GetTransactionResponse:
    log_context = {
        "layer": "router",
        "function": "get_transactions",
        "input": {"user_id": user_id, "page_number": page_number, "page_size": page_size, "from_date": from_date, "to_date": to_date, "budget_id": budget_id, "transaction_type": transaction_type},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetTransactionPayload(
            user_id=user_id,
            page_number=page_number,
            page_size=page_size,
            from_date=from_date,
            to_date=to_date,
            budget_id=str(budget_id) if budget_id else None,
            transaction_type=transaction_type.value if transaction_type else None,
        )

        transaction = TransactionUseCase()

        transactions_data = transaction.get_transactions(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": transactions_data})
        return transactions_data
    except TransactionNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error fetching transactions for user {user_id}: {e}")
        raise e


@router.post(
    "/transaction",
    response_model=CreateTransactionResponse,
    description="Create a transaction."
)
def create_transaction(
    user_id: str = Depends(get_user_id),
    request: CreateTransactionRequest = Body(...)
) -> CreateTransactionResponse:
    log_context = {
        "layer": "router",
        "function": "create_transaction",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        budget_id = str(request.budget_id) if request.budget_id else None
        transaction_type = request.transaction_type.value
        transaction_info = request.transaction_info
        transaction_amount = request.transaction_amount
        transaction_date = request.transaction_date

        payload = CreateTransactionPayload(
            user_id=user_id,
            budget_id=budget_id,
            transaction_type=transaction_type,
            transaction_info=transaction_info,
            transaction_amount=transaction_amount,
            transaction_date=transaction_date
        )

        transaction = TransactionUseCase()

        response = transaction.create_transaction(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": response})
        return response
    except TransactionNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error creating transaction for user {user_id}: {e}")
        raise e


@router.put(
    "/transaction/{transaction_id}",
    response_model=UpdateTransactionResponse,
    description="Update a transaction. Its budget's spent amount is updated with it."
)
def update_transaction(
    user_id: str = Depends(get_user_id),
    transaction_id: UUID = Path(..., description="ID of the transaction", examples=["3f8e2b10-6c4d-5a7e-8b91-0d2c4e6f8a13"]),
    request: UpdateTransactionRequest = Body(...)
) -> UpdateTransactionResponse:
    log_context = {
        "layer": "router",
        "function": "update_transaction",
        "input": {"user_id": user_id, "transaction_id": transaction_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        payload = UpdateTransactionPayload(
            user_id=user_id,
            transaction_id=str(transaction_id),
            budget_id=str(request.budget_id) if request.budget_id else None,
            transaction_type=request.transaction_type.value if request.transaction_type else None,
            transaction_info=request.transaction_info,
            transaction_amount=request.transaction_amount,
            transaction_date=request.transaction_date
        )

        transaction = TransactionUseCase()

        response = transaction.update_transaction(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": response})
        return response
    except TransactionNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in update_transaction: {e}")
        raise e


@router.delete(
    "/transaction/{transaction_id}",
    response_model=DeleteTransactionResponse,
    description="Delete a transaction. An expense is taken off its budget's spent amount."
)
def delete_transaction(
    user_id: str = Depends(get_user_id),
    transaction_id: UUID = Path(..., description="ID of the transaction", examples=["3f8e2b10-6c4d-5a7e-8b91-0d2c4e6f8a13"])
) -> DeleteTransactionResponse:
    log_context = {
        "layer": "router",
        "function": "delete_transaction",
        "input": {"user_id": user_id, "transaction_id": transaction_id},
    }
    logger.info("Input received", log_context)

    try:
        payload = DeleteTransactionPayload(
            user_id=user_id,
            transaction_id=str(transaction_id)
        )

        transaction = TransactionUseCase()

        response = transaction.delete_transaction(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": response})
        return response
    except TransactionNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in delete_transaction: {e}")
        raise e
