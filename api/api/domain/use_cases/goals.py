from shared.logger import Logger
from shared.Utility.generate_id import generate_goal_id
from domain.database.goals import GoalsDatabase
from domain.models.io_models.goals_io_models import (
    GoalDetail,
    GoalSummary,
    GetGoalListResponse,
    GetGoalPayload,
    GetGoalDBRequest,
    AddGoalDetailDBRequest,
    AddGoalDetailDBRequest,
    CreateGoalDetailPayload,
    GoalsOverviewResponse,
    UpdateGoalDetailPayload,
    EditGoalDetailDBRequest,
    DeleteGoalDetailDBRequest,
    DeleteGoalDetailPayload,
    AddAmountToGoalDetailPayload,
    AddAmountToGoalDetailDBRequest,
    GetGoalsDBRequest,
    GetGoalDetailsPayload,
    UpdateGoalDetailPayload,
    EditGoalDetailDBRequest,
    DeleteGoalDetailDBRequest,
    DeleteGoalDetailPayload,
    AddAmountToGoalDetailPayload,
    AddAmountToGoalDetailDBRequest,
    GetGoalsDBRequest,
    CreateGoalResponse,
    EditGoalResponse,
    DeleteGoalResponse,
    AddAmountToGoalResponse
)
from domain.exceptions import GoalNotFoundException

logger = Logger(__name__)

class GoalsUseCase:
    def __init__(self):
        self.goal_database = GoalsDatabase()

        self.user_id = None
        self.goal_id = None

    def get_goals_overview(self, user_id: str) -> GoalsOverviewResponse:
        log_context = {
            "layer": "use_case",
            "function": "get_goals_overview",
            "input": {"user_id": user_id},
        }
        logger.debug("Input received", log_context)

        try:
            self.user_id = user_id
            self.total_goals_count = self.goal_database.get_total_goals_count(self.user_id)
            self.total_goals_completed = self.goal_database.get_total_goals_completed(self.user_id)
            self.total_amount_saved = self.goal_database.get_total_amount_saved(self.user_id)
            self.total_goal_amount = self.goal_database.get_total_goals_amount(self.user_id)
            response = GoalsOverviewResponse(
                total_goals_count=self.total_goals_count,
                total_goals_completed=self.total_goals_completed,
                total_amount_saved=float(self.total_amount_saved),
                total_goal_amount=float(self.total_goal_amount),
            )
            logger.debug("Response", {**log_context, "response": response})
            return response
        except Exception as e:
            logger.error(f"Error in get_goals_overview use case: {e}")
            raise e


    def get_goals(self, payload: GetGoalDetailsPayload) -> GetGoalListResponse:
        log_context = {
            "layer": "use_case",
            "function": "get_goals",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            self.user_id = payload.user_id

            page_number = payload.page_number if payload.page_number else 1
            page_size = payload.page_size if payload.page_size else 10
            offset = (page_number - 1) * page_size

            # Fetch one extra record to determine has_more
            db_request = GetGoalsDBRequest(
                user_id=self.user_id,
                limit=page_size + 1,
                offset=offset
            )
            goal_details = self.goal_database.get_goal_details(db_request=db_request)

            # Check if there are more records
            has_more = len(goal_details.goal_details) > page_size
            
            # Return only the requested page size
            goals_to_return = goal_details.goal_details[:page_size]

            response = GetGoalListResponse(
                goals=[
                    GoalSummary(goal_id=goal.goal_id, goal_name=goal.goal_name)
                    for goal in goals_to_return
                ],
                has_more=has_more
            )
            logger.debug("Response", {**log_context, "response": response})
            return response
        except Exception as e:
            logger.error(f"Error in get_goals use case: {e}")
            raise e


    def get_goal_by_id(self, payload: GetGoalPayload) -> GoalDetail:
        log_context = {
            "layer": "use_case",
            "function": "get_goal_by_id",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            self.user_id = payload.user_id
            self.goal_id = payload.goal_id

            db_request = GetGoalDBRequest(
                user_id=self.user_id,
                goal_id=self.goal_id
            )

            goal = self.goal_database.get_goal_by_id(
                db_request=db_request
            )

            target = goal.goal_target_amount
            current = goal.goal_current_amount
            goal.goal_remaining_amount = target - current
            goal.goal_percentage = current / target * 100 if target > 0 else 0

            logger.debug("Response", {**log_context, "response": goal})
            return goal
        except GoalNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in get_goal_by_id use case: {e}")
            raise e


    def create_goal(self, payload: CreateGoalDetailPayload) -> CreateGoalResponse:
        log_context = {
            "layer": "use_case",
            "function": "create_goal",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            self.user_id = payload.user_id
            self.goal_name = payload.goal_name
            self.goal_description = payload.goal_description
            self.goal_target_amount = payload.goal_target_amount
            self.goal_current_amount = 0

            self.goal_id = generate_goal_id(
                goal_name=self.goal_name, 
                user_id=self.user_id
            )

            db_request = AddGoalDetailDBRequest(
                goal_id=self.goal_id,
                user_id=self.user_id,
                goal_name=self.goal_name,
                goal_description=self.goal_description,
                goal_target_amount=float(self.goal_target_amount),
                goal_current_amount=float(self.goal_current_amount),
            )

            status = self.goal_database.create_goal(
                db_request=db_request
            )

            logger.debug("Response", {**log_context, "response": status})
            return status
        except Exception as e:
            logger.error(f"Error in create_goal use case: {e}")
            raise e

    def edit_goal(self, payload: UpdateGoalDetailPayload) -> EditGoalResponse:
        log_context = {
            "layer": "use_case",
            "function": "edit_goal",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            self.user_id = payload.user_id
            self.goal_id = payload.goal_id
            self.goal_name = getattr(payload, 'goal_name', None)
            self.goal_description = getattr(payload, 'goal_description', None)
            self.goal_target_amount = getattr(payload, 'goal_target_amount', None)
            self.goal_current_amount = getattr(payload, 'goal_current_amount', None)
            db_request = EditGoalDetailDBRequest(
                user_id=self.user_id,
                goal_id=self.goal_id,
                goal_name=self.goal_name,
                goal_description=self.goal_description,
                goal_target_amount=float(self.goal_target_amount) if self.goal_target_amount is not None else None,
                goal_current_amount=float(self.goal_current_amount) if self.goal_current_amount is not None else None,
            )
            status = self.goal_database.edit_goal(db_request=db_request)
            logger.debug("Response", {**log_context, "response": status})
            return status
        except Exception as e:
            logger.error(f"Error in edit_goal use case: {e}")
            raise e

    def delete_goal(self, payload: DeleteGoalDetailPayload) -> DeleteGoalResponse:
        log_context = {
            "layer": "use_case",
            "function": "delete_goal",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            self.user_id = payload.user_id
            self.goal_id = payload.goal_id
            db_request = DeleteGoalDetailDBRequest(
                user_id=self.user_id, goal_id=self.goal_id
            )
            status = self.goal_database.delete_goal(db_request=db_request)
            logger.debug("Response", {**log_context, "response": status})
            return status
        except Exception as e:
            logger.error(f"Error in delete_goal use case: {e}")
            raise e

    def add_amount_to_goal(self, payload: AddAmountToGoalDetailPayload) -> AddAmountToGoalResponse:
        log_context = {
            "layer": "use_case",
            "function": "add_amount_to_goal",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            self.user_id = payload.user_id
            self.goal_id = payload.goal_id
            self.amount_to_add = payload.amount_to_add
            db_request = AddAmountToGoalDetailDBRequest(
                user_id=self.user_id,
                goal_id=self.goal_id,
                amount_to_add=self.amount_to_add,
            )
            status = self.goal_database.add_amount_to_goal(db_request=db_request)
            logger.debug("Response", {**log_context, "response": status})
            return status
        except Exception as e:
            logger.error(f"Error in add_amount_to_goal use case: {e}")
            raise e
