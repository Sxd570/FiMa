from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Body, Query, Depends, Path
from api_definitions.dependencies import get_user_id
from constants import LimitConstants
from shared.logger import Logger
from domain.use_cases.goals import GoalsUseCase
from domain.models.io_models.goals_io_models import (
    CreateGoalDetailRequest,
    CreateGoalDetailPayload,
    UpdateGoalDetailRequest,
    UpdateGoalDetailPayload,
    DeleteGoalDetailPayload,
    AddAmountToGoalDetailPayload,
    AddAmountToGoalDetailRequest,
    GetGoalDetailsPayload,
    GoalsOverviewResponse,
    GetGoalListResponse,
    GoalDetail,
    GetGoalPayload,
    CreateGoalResponse,
    EditGoalResponse,
    DeleteGoalResponse,
    AddAmountToGoalResponse
)
from domain.exceptions import GoalNotFoundException

logger = Logger(__name__)
router = APIRouter()


@router.get(
    "/goal/overview",
    response_model=GoalsOverviewResponse,
    description="Get the summary of savings goals."
)
async def get_goals_overview(
    user_id: str = Depends(get_user_id)
) -> GoalsOverviewResponse:
    log_context = {
        "layer": "router",
        "function": "get_goals_overview",
        "input": {"user_id": user_id},
    }
    logger.info("Input received", log_context)

    try:
        goals = GoalsUseCase()

        goals_overview = goals.get_goals_overview(user_id)

        logger.debug("Response", {**log_context, "response": goals_overview})
        return goals_overview
    except Exception as e:
        logger.error(f"Error in get_goals_overview: {e}")
        raise e


@router.get(
    "/goal",
    response_model=GetGoalListResponse,
    description="List the savings goals."
)
async def get_goals(
    user_id: str = Depends(get_user_id),
    page_number: Optional[int] = Query(1, ge=1, le=LimitConstants.KEY_MAX_PAGE_NUMBER.value, description="Page to return, default 1", examples=[1]),
    page_size: Optional[int] = Query(10, ge=1, le=LimitConstants.KEY_MAX_PAGE_SIZE.value, description="Number of items per page, default 10", examples=[10])
) -> GetGoalListResponse:
    log_context = {
        "layer": "router",
        "function": "get_goals",
        "input": {"user_id": user_id, "page_number": page_number, "page_size": page_size},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetGoalDetailsPayload(
            user_id=user_id,
            page_number=page_number,
            page_size=page_size
        )

        goals = GoalsUseCase()

        goal_list = goals.get_goals(payload)

        logger.debug("Response", {**log_context, "response": goal_list})
        return goal_list
    except Exception as e:
        logger.error(f"Error in get_goals: {e}")
        raise e


@router.post(
    "/goal",
    response_model=CreateGoalResponse,
    description="Create a savings goal."
)
async def create_goal(
    user_id: str = Depends(get_user_id),
    request: CreateGoalDetailRequest = Body(...)
) -> CreateGoalResponse:
    log_context = {
        "layer": "router",
        "function": "create_goal",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        payload = CreateGoalDetailPayload(
            user_id=user_id,
            goal_name=request.goal_name,
            goal_description=request.goal_description,
            goal_target_amount=request.goal_target_amount,
            goal_target_date=request.goal_target_date
        )

        goals = GoalsUseCase()

        status = goals.create_goal(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": status})
        return status
    except Exception as e:
        logger.error(f"Error in create_goal: {e}")
        raise e


@router.get(
    "/goal/{goal_id}",
    response_model=GoalDetail,
    description="Get the details of a savings goal."
)
async def get_goal_by_id(
    user_id: str = Depends(get_user_id),
    goal_id: UUID = Path(..., description="ID of the goal", examples=["7c1f4a90-3b2e-5d18-9f6a-2e8b4c0d1a35"])
) -> GoalDetail:
    log_context = {
        "layer": "router",
        "function": "get_goal_by_id",
        "input": {"user_id": user_id, "goal_id": goal_id},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetGoalPayload(
            user_id=user_id,
            goal_id=str(goal_id)
        )

        goals = GoalsUseCase()

        response = goals.get_goal_by_id(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": response})
        return response
    except GoalNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in get_goal_by_id: {e}")
        raise e


@router.put(
    "/goal/{goal_id}",
    response_model=EditGoalResponse,
    description="Update a savings goal."
)
async def edit_goal(
    user_id: str = Depends(get_user_id),
    goal_id: UUID = Path(..., description="ID of the goal", examples=["7c1f4a90-3b2e-5d18-9f6a-2e8b4c0d1a35"]),
    request: UpdateGoalDetailRequest = Body(...)
) -> EditGoalResponse:
    log_context = {
        "layer": "router",
        "function": "edit_goal",
        "input": {"user_id": user_id, "goal_id": goal_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        payload = UpdateGoalDetailPayload(
            user_id=user_id,
            goal_id=str(goal_id),
            goal_name=request.goal_name,
            goal_description=request.goal_description,
            goal_target_amount=request.goal_target_amount,
            goal_current_amount=request.goal_current_amount,
            goal_target_date=request.goal_target_date
        )

        goals = GoalsUseCase()

        status = goals.edit_goal(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": status})
        return status
    except GoalNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in edit_goal: {e}")
        raise e


@router.delete(
    "/goal/{goal_id}",
    response_model=DeleteGoalResponse,
    description="Delete a savings goal."
)
async def delete_goal(
    user_id: str = Depends(get_user_id),
    goal_id: UUID = Path(..., description="ID of the goal", examples=["7c1f4a90-3b2e-5d18-9f6a-2e8b4c0d1a35"])
) -> DeleteGoalResponse:
    log_context = {
        "layer": "router",
        "function": "delete_goal",
        "input": {"user_id": user_id, "goal_id": goal_id},
    }
    logger.info("Input received", log_context)

    try:
        payload = DeleteGoalDetailPayload(
            goal_id=str(goal_id),
            user_id=user_id
        )

        goals = GoalsUseCase()

        status = goals.delete_goal(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": status})
        return status
    except GoalNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in delete_goal: {e}")
        raise e


@router.patch(
    "/goal/{goal_id}",
    response_model=AddAmountToGoalResponse,
    description="Add money to a savings goal."
)
async def add_amount_to_goal(
    user_id: str = Depends(get_user_id),
    goal_id: UUID = Path(..., description="ID of the goal", examples=["7c1f4a90-3b2e-5d18-9f6a-2e8b4c0d1a35"]),
    request: AddAmountToGoalDetailRequest = Body(...)
) -> AddAmountToGoalResponse:
    log_context = {
        "layer": "router",
        "function": "add_amount_to_goal",
        "input": {"user_id": user_id, "goal_id": goal_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        payload = AddAmountToGoalDetailPayload(
            user_id=user_id,
            goal_id=str(goal_id),
            amount_to_add=request.amount_to_add
        )

        goals = GoalsUseCase()

        status = goals.add_amount_to_goal(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": status})
        return status
    except GoalNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in add_amount_to_goal: {e}")
        raise e
