from uuid import UUID
from fastapi import APIRouter, Body, Path, Query
from shared.logger import Logger
from typing import Optional
from domain.use_cases.transaction import TransactionUseCase
from domain.models.io_models.transaction_io_models import (
    GetTransactionPayload,
    CreateTransactionRequest,
    CreateTransactionPayload,
    GetTransactionResponse,
    CreateTransactionResponse
)
from domain.exceptions import TransactionNotFoundException

router = APIRouter()
logger = Logger(__name__)


@router.get("/transactions/{user_id}", response_model=GetTransactionResponse)
def get_transactions(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"]),
    limit: Optional[int] = Query(None, ge=1, description="Limit the number of transactions returned", examples=[15]),
    offset: Optional[int] = Query(None, ge=0, description="Offset for pagination", examples=[0]),
    from_date: Optional[str] = Query(None, description="Filter from date (YYYY-MM-DD)", examples=["2026-12-01"]),
    to_date: Optional[str] = Query(None, description="Filter to date (YYYY-MM-DD)", examples=["2026-12-31"]),
    budget_id: Optional[UUID] = Query(None, description="Filter by budget ID", examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"])
):
    log_context = {
        "layer": "router",
        "function": "get_transactions",
        "input": {"user_id": user_id, "limit": limit, "offset": offset, "from_date": from_date, "to_date": to_date, "budget_id": budget_id},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetTransactionPayload(
            user_id=str(user_id),
            limit=limit,
            offset=offset,
            from_date=from_date,
            to_date=to_date,
            budget_id=str(budget_id) if budget_id else None,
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
    

@router.post("/transactions/{user_id}", response_model=CreateTransactionResponse)
def create_transaction(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"]),
    request: CreateTransactionRequest = Body(...)
):
    log_context = {
        "layer": "router",
        "function": "create_transaction",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        budget_id = request.budget_id
        transaction_type = request.transaction_type
        transaction_info = request.transaction_info
        transaction_amount = request.transaction_amount
        transaction_date = request.transaction_date

        payload = CreateTransactionPayload(
            user_id=str(user_id),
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
    

@router.put("/transactions/{user_id}")
def update_transaction(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"])
):
    log_context = {
        "layer": "router",
        "function": "update_transaction",
        "input": {"user_id": user_id},
    }
    logger.info("Input received", log_context)

    try:
        logger.debug("Response", {**log_context, "response": None})
    except Exception as e:
        logger.error(f"Error updating transaction for user {user_id}: {e}")
        raise e


@router.delete("/transactions/{user_id}")
def delete_transaction(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"])
):
    log_context = {
        "layer": "router",
        "function": "delete_transaction",
        "input": {"user_id": user_id},
    }
    logger.info("Input received", log_context)

    try:
        logger.debug("Response", {**log_context, "response": None})
    except Exception as e:
        logger.error(f"Error deleting transaction for user {user_id}: {e}")
        raise e