from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Body, Path, Query, Depends
from api_definitions.dependencies import get_user_id
from constants import LimitConstants
from domain.models.io_models.field_types import MONTH_PATTERN

from shared.logger import Logger
from domain.use_cases.budget import BudgetUseCase
from domain.models.io_models.budget_io_models import (
    GetBudgetOverviewRequest,
    GetBudgetOverviewPayload,
    GetBudgetDetailsRequest,
    GetBudgetDetailsPayload,
    EditBudgetDetailRequest,
    EditBudgetDetailPayload,
    DeleteBudgetDetailPayload,
    CreateBudgetRequest,
    CreateBudgetPayload,
    GetBudgetOverviewResponse,
    GetBudgetListResponse,
    BudgetDetail,
    GetBudgetPayload,
    EditBudgetResponse,
    DeleteBudgetResponse,
    CreateBudgetResponse
)
from domain.exceptions import BudgetNotFoundException

logger = Logger(__name__)
router = APIRouter()


@router.get(
    "/budget/overview",
    response_model=GetBudgetOverviewResponse,
    description="Get the budget summary of a month."
)
async def get_budget_overview(
    user_id: str = Depends(get_user_id),
    month: str = Query(..., pattern=MONTH_PATTERN, description="Month to report on, in YYYY-MM format", examples=["2026-12"])
) -> GetBudgetOverviewResponse:
    log_context = {
        "layer": "router",
        "function": "get_budget_overview",
        "input": {"user_id": user_id, "month": month},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetBudgetOverviewPayload(
            user_id=user_id,
            date=month
        )

        budget = BudgetUseCase()

        budget_overview = budget.get_budget_overview(payload=payload)

        logger.debug("Response", {**log_context, "response": budget_overview})
        return budget_overview
    except Exception as e:
        logger.error(f"Error in get_budget_overview: {e}")
        raise e


@router.get(
    "/budget",
    response_model=GetBudgetListResponse,
    description="List the budgets of a month."
)
async def get_budgets(
    user_id: str = Depends(get_user_id),
    month: str = Query(..., pattern=MONTH_PATTERN, description="Month to report on, in YYYY-MM format", examples=["2026-12"]),
    page_number: Optional[int] = Query(1, ge=1, le=LimitConstants.KEY_MAX_PAGE_NUMBER.value, description="Page to return, default 1", examples=[1]),
    page_size: Optional[int] = Query(10, ge=1, le=LimitConstants.KEY_MAX_PAGE_SIZE.value, description="Number of items per page, default 10", examples=[10])
) -> GetBudgetListResponse:
    log_context = {
        "layer": "router",
        "function": "get_budgets",
        "input": {"user_id": user_id, "month": month, "page_number": page_number, "page_size": page_size},
    }
    logger.info("Input received", log_context)

    try:
        budget = BudgetUseCase()

        payload = GetBudgetDetailsPayload(
            user_id=user_id,
            date=month,
            page_number=page_number,
            page_size=page_size
        )

        budgets = budget.get_budgets(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": budgets})
        return budgets
    except Exception as e:
        logger.error(f"Error in get_budgets: {e}")
        raise e


@router.get(
    "/budget/{budget_id}",
    response_model=BudgetDetail,
    description="Get the details of a budget."
)
async def get_budget_by_id(
    user_id: str = Depends(get_user_id),
    budget_id: UUID = Path(..., description="ID of the budget", examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"])
) -> BudgetDetail:
    log_context = {
        "layer": "router",
        "function": "get_budget_by_id",
        "input": {"user_id": user_id, "budget_id": budget_id},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetBudgetPayload(
            user_id=user_id,
            budget_id=str(budget_id)
        )

        budget = BudgetUseCase()

        response = budget.get_budget_by_id(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": response})
        return response
    except BudgetNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in get_budget_by_id: {e}")
        raise e


@router.patch(
    "/budget/{budget_id}",
    response_model=EditBudgetResponse,
    description="Update the limit of a budget."
)
async def edit_budget_limit(
    user_id: str = Depends(get_user_id),
    budget_id: UUID = Path(..., description="ID of the budget", examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"]),
    request: EditBudgetDetailRequest = Body(...)
) -> EditBudgetResponse:
    log_context = {
        "layer": "router",
        "function": "edit_budget_limit",
        "input": {"user_id": user_id, "budget_id": budget_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        new_budget_limit = request.new_budget_limit

        payload = EditBudgetDetailPayload(
            budget_id=str(budget_id),
            new_budget_limit=new_budget_limit,
            user_id=user_id
        )

        budget = BudgetUseCase()

        updated_budget_status = budget.edit_budget_limit(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": updated_budget_status})
        return updated_budget_status
    except BudgetNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in edit_budget_limit: {e}")
        raise e


@router.delete(
    "/budget/{budget_id}",
    response_model=DeleteBudgetResponse,
    description="Delete a budget."
)
async def delete_budget(
    user_id: str = Depends(get_user_id),
    budget_id: UUID = Path(..., description="ID of the budget", examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"])
) -> DeleteBudgetResponse:
    log_context = {
        "layer": "router",
        "function": "delete_budget",
        "input": {"user_id": user_id, "budget_id": budget_id},
    }
    logger.info("Input received", log_context)

    try:
        budget = BudgetUseCase()

        payload = DeleteBudgetDetailPayload(
            budget_id=str(budget_id),
            user_id=user_id
        )

        deletion_status = budget.delete_budget(payload=payload)

        logger.debug("Response", {**log_context, "response": deletion_status})
        return deletion_status
    except BudgetNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in delete_budget: {e}")
        raise e


@router.post(
    "/budget",
    response_model=CreateBudgetResponse,
    description="Create a budget."
)
async def create_budget(
    user_id: str = Depends(get_user_id),
    request: CreateBudgetRequest = Body(...)
) -> CreateBudgetResponse:
    log_context = {
        "layer": "router",
        "function": "create_budget",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        budget_limit_amount = request.budget_limit
        name = request.budget_name
        month = request.budget_month
        description = request.description

        payload = CreateBudgetPayload(
            user_id=user_id,
            month=month,
            budget_limit_amount=budget_limit_amount,
            name=name,
            description=description
        )

        budget = BudgetUseCase()
        creation_status = budget.create_budget(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": creation_status})
        return creation_status
    except Exception as e:
        logger.error(f"Error in create_budget: {e}")
        raise e