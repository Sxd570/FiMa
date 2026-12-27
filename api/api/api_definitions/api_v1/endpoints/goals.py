from uuid import UUID
from fastapi import APIRouter, Body, Query, Depends
from api_definitions.dependencies import get_user_id
from shared.logger import Logger
from domain.use_cases.goals import GoalsUseCase
from domain.models.io_models.goals_io_models import (
    CreateGoalDetailRequest,
    CreateGoalDetailPayload,
    UpdateGoalDetailRequest,
    UpdateGoalDetailPayload,
    DeleteGoalDetailRequest,
    DeleteGoalDetailPayload,
    AddAmountToGoalDetailPayload,
    AddAmountToGoalDetailRequest,
    GetGoalDetailsPayload,
    GoalsOverviewResponse,
    GoalsDetailsResponse,
    CreateGoalResponse,
    EditGoalResponse,
    DeleteGoalResponse,
    AddAmountToGoalResponse
)
from domain.exceptions import GoalNotFoundException

logger = Logger(__name__)
router = APIRouter()

@router.get("/goals/overview", response_model=GoalsOverviewResponse)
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
    

@router.get("/goals", response_model=GoalsDetailsResponse)
async def get_goal_details(
    user_id: str = Depends(get_user_id),
    limit: int = Query(None, description="Maximum number of items to return (15 if left out)", examples=[15]),
    offset: int = Query(None, description="Number of items to skip, for pagination", examples=[0])
) -> GoalsDetailsResponse:
    log_context = {
        "layer": "router",
        "function": "get_goal_details",
        "input": {"user_id": user_id, "limit": limit, "offset": offset},
    }
    logger.info("Input received", log_context)

    try:
        goals = GoalsUseCase()
        payload = GetGoalDetailsPayload(
            user_id=user_id,
            limit=limit,
            offset=offset
        )
        goal_details = goals.get_goal_details(payload)
        logger.debug("Response", {**log_context, "response": goal_details})
        return goal_details
    except Exception as e:
        logger.error(f"Error in get_goal_details: {e}")
        raise e
    

@router.post("/goals", response_model=CreateGoalResponse)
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
            goal_target_amount=request.goal_target_amount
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
    

@router.put("/goals", response_model=EditGoalResponse)
async def edit_goal(
    user_id: str = Depends(get_user_id),
    request: UpdateGoalDetailRequest = Body(...)
) -> EditGoalResponse:
    log_context = {
        "layer": "router",
        "function": "edit_goal",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        payload = UpdateGoalDetailPayload(
            user_id=user_id,
            goal_id=request.goal_id,
            goal_name=request.goal_name,
            goal_description=request.goal_description,
            goal_target_amount=request.goal_target_amount,
            goal_current_amount=request.goal_current_amount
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
    

@router.delete("/goals", response_model=DeleteGoalResponse)
async def delete_goal(
    user_id: str = Depends(get_user_id),
    request: DeleteGoalDetailRequest = Body(...)
) -> DeleteGoalResponse:
    log_context = {
        "layer": "router",
        "function": "delete_goal",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        payload = DeleteGoalDetailPayload(
            goal_id=request.goal_id,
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
    

@router.patch("/goals", response_model=AddAmountToGoalResponse)
async def add_amount_to_goal(
    user_id: str = Depends(get_user_id),
    request: AddAmountToGoalDetailRequest = Body(...)
) -> AddAmountToGoalResponse:
    log_context = {
        "layer": "router",
        "function": "add_amount_to_goal",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        payload = AddAmountToGoalDetailPayload(
            user_id=user_id,
            goal_id=request.goal_id,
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
    
