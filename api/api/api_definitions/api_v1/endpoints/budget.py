from uuid import UUID
from fastapi import APIRouter, Body, Path, Query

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
    GetBudgetDetailsResponse,
    EditBudgetResponse,
    DeleteBudgetResponse,
    CreateBudgetResponse
)
from domain.exceptions import BudgetNotFoundException

logger = Logger(__name__)
router = APIRouter()


@router.get("/budget/{user_id}/overview", response_model=GetBudgetOverviewResponse)
async def get_budget_overview(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"]),
    month: str = Query(..., description="Month to report on, in YYYY-MM format", examples=["2026-12"])
):
    log_context = {
        "layer": "router",
        "function": "get_budget_overview",
        "input": {"user_id": user_id, "month": month},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetBudgetOverviewPayload(
            user_id=str(user_id),
            date=month
        )

        budget = BudgetUseCase()

        budget_overview = budget.get_budget_overview(payload=payload)

        logger.debug("Response", {**log_context, "response": budget_overview})
        return budget_overview
    except Exception as e:
        logger.error(f"Error in get_budget_overview: {e}")
        raise e
    

@router.get("/budget/{user_id}/details", response_model=GetBudgetDetailsResponse)
async def get_budget_details(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"]),
    month: str = Query(..., description="Month to report on, in YYYY-MM format", examples=["2026-12"]),
    limit: int = Query(None, description="Maximum number of items to return (15 if left out)", examples=[15]),
    offset: int = Query(None, description="Number of items to skip, for pagination", examples=[0])
):
    log_context = {
        "layer": "router",
        "function": "get_budget_details",
        "input": {"user_id": user_id, "month": month, "limit": limit, "offset": offset},
    }
    logger.info("Input received", log_context)

    try:
        budget = BudgetUseCase()

        payload = GetBudgetDetailsPayload(
            user_id=str(user_id),
            date=month,
            limit=limit,
            offset=offset
        )

        budget_details = budget.get_budget_details(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": budget_details})
        return budget_details
    except Exception as e:
        logger.error(f"Error in get_budget_details: {e}")
        raise e
    

@router.patch("/budget/{user_id}/edit_limit/{budget_id}", response_model=EditBudgetResponse)
async def edit_budget_limit(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"]),
    budget_id: UUID = Path(..., description="ID of the budget", examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"]),
    request: EditBudgetDetailRequest = Body(...)
):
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
            user_id=str(user_id)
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


@router.delete("/budget/{user_id}/delete/{budget_id}", response_model=DeleteBudgetResponse)
async def delete_budget(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"]),
    budget_id: UUID = Path(..., description="ID of the budget", examples=["d2b2bb41-aa4f-5e9b-bd87-a4a4edf6b25d"])
):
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
            user_id=str(user_id)
        )

        deletion_status = budget.delete_budget(payload=payload)

        logger.debug("Response", {**log_context, "response": deletion_status})
        return deletion_status
    except BudgetNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in delete_budget: {e}")
        raise e
    

@router.post("/budget/{user_id}/create", response_model=CreateBudgetResponse)
async def create_budget(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"]),
    request: CreateBudgetRequest = Body(...)
):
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
            user_id=str(user_id),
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