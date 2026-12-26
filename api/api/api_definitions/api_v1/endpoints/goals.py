from fastapi import APIRouter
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
    GetGoalsDashboardRequest,
    GetGoalsDashboardPayload,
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

@router.get("/goals/overview/{user_id}", response_model=GoalsOverviewResponse)
async def get_goals_overview(user_id: str):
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
    

@router.get("/goals/{user_id}", response_model=GoalsDetailsResponse)
async def get_goal_details(
    user_id: str,
    limit: int = None,
    offset: int = None
):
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
    

@router.post("/goals/{user_id}", response_model=CreateGoalResponse)
async def create_goal(user_id: str, request: CreateGoalDetailRequest):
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
    

@router.put("/goals/{user_id}", response_model=EditGoalResponse)
async def edit_goal(user_id: str, request: UpdateGoalDetailRequest):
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
    

@router.delete("/goals/{user_id}", response_model=DeleteGoalResponse)
async def delete_goal(user_id: str, request: DeleteGoalDetailRequest):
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
    

@router.patch("/goals/{user_id}", response_model=AddAmountToGoalResponse)
async def add_amount_to_goal(user_id: str, request: AddAmountToGoalDetailRequest):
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
    

@router.get("/goals/dashboard/{user_id}", response_model=GoalsDetailsResponse)
async def get_goals_dashboard(user_id: str, request: GetGoalsDashboardRequest):
    log_context = {
        "layer": "router",
        "function": "get_goals_dashboard",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetGoalsDashboardPayload(
            user_id=user_id,
            limit=request.limit,
            offset=request.offset
        )

        goals = GoalsUseCase()

        dashboard_data = goals.get_goals_dashboard(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": dashboard_data})
        return dashboard_data
    except Exception as e:
        logger.error(f"Error in get_goals_dashboard: {e}")
        raise e