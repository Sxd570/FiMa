from typing import Optional
from uuid import UUID

from constants import APIConstants, GoalConstants
from models.goal_models import (
    GetGoalsOverviewResponse,
    GetGoalsResponse,
    GoalSummary,
    CreateGoalResponse,
    DeleteGoalResponse,
    EditGoalResponse,
    AddAmountToGoalResponse,
    GoalDetail,
)
from utils.api_request import APIRequest
from utils.logger import Logger


logger = Logger(__name__)


class GoalDomain:
    """
    Domain layer for goal-related MCP tools.
    """

    def get_goals_overview(self, user_id: UUID) -> GetGoalsOverviewResponse:
        try:
            endpoint = "/goal/overview"
            
            api_request = APIRequest(
                http_method=APIConstants.KEY_GET_METHOD.value,
                endpoint=endpoint,
                user_id=user_id,
            )

            response = api_request.send_request()

            return GetGoalsOverviewResponse(
                total_goals_count=response.get(GoalConstants.KEY_TOTAL_GOALS_COUNT.value),
                total_goals_completed=response.get(GoalConstants.KEY_TOTAL_GOALS_COMPLETED.value),
                total_amount_saved=response.get(GoalConstants.KEY_TOTAL_AMOUNT_SAVED.value),
                total_goal_amount=response.get(GoalConstants.KEY_TOTAL_GOAL_AMOUNT.value),
            )
        except Exception as e:
            logger.error(f"Error in GoalDomain.get_goals_overview: {str(e)}")
            raise

    def get_goals(
        self,
        user_id: UUID,
        page_number: int = 1,
        page_size: int = 10,
    ) -> GetGoalsResponse:
        try:
            endpoint = "/goal"
            params = {
                GoalConstants.KEY_PAGE_NUMBER.value: page_number,
                GoalConstants.KEY_PAGE_SIZE.value: page_size,
            }

            api_request = APIRequest(
                http_method=APIConstants.KEY_GET_METHOD.value,
                endpoint=endpoint,
                params=params,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            goals = [
                GoalSummary(
                    goal_id=item.get(GoalConstants.KEY_GOAL_ID.value),
                    goal_name=item.get(GoalConstants.KEY_GOAL_NAME.value),
                )
                for item in response_data.get(GoalConstants.KEY_GOALS.value) or []
            ]

            return GetGoalsResponse(
                goals=goals,
                has_more=response_data.get(GoalConstants.KEY_HAS_MORE.value),
            )
        except Exception as e:
            logger.error(f"Error in GoalDomain.get_goals: {str(e)}")
            raise

    def get_goal_by_id(
        self,
        user_id: UUID,
        goal_id: UUID,
    ) -> GoalDetail:
        try:
            endpoint = f"/goal/{goal_id}"

            api_request = APIRequest(
                http_method=APIConstants.KEY_GET_METHOD.value,
                endpoint=endpoint,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            return GoalDetail(
                goal_id=response_data.get(GoalConstants.KEY_GOAL_ID.value),
                goal_name=response_data.get(GoalConstants.KEY_GOAL_NAME.value),
                goal_description=response_data.get(GoalConstants.KEY_GOAL_DESCRIPTION.value),
                goal_target_amount=response_data.get(GoalConstants.KEY_GOAL_TARGET_AMOUNT.value),
                goal_current_amount=response_data.get(GoalConstants.KEY_GOAL_CURRENT_AMOUNT.value),
                goal_remaining_amount=response_data.get(GoalConstants.KEY_GOAL_REMAINING_AMOUNT.value),
                goal_percentage=response_data.get(GoalConstants.KEY_GOAL_PERCENTAGE.value),
                is_goal_reached=response_data.get(GoalConstants.KEY_IS_GOAL_REACHED.value),
                goal_start_date=response_data.get(GoalConstants.KEY_GOAL_START_DATE.value),
                goal_target_date=response_data.get(GoalConstants.KEY_GOAL_TARGET_DATE.value),
            )
        except Exception as e:
            logger.error(f"Error in GoalDomain.get_goal_by_id: {str(e)}")
            raise

    def create_goal(
        self,
        user_id: UUID,
        goal_name: str,
        goal_description: Optional[str],
        goal_target_amount: int,
        goal_target_date: Optional[str] = None,
    ) -> CreateGoalResponse:
        try:
            endpoint = "/goal"

            payload = {
                GoalConstants.KEY_GOAL_NAME.value: goal_name,
                GoalConstants.KEY_GOAL_TARGET_AMOUNT.value: goal_target_amount,
            }
            if goal_description is not None:
                payload[GoalConstants.KEY_GOAL_DESCRIPTION.value] = goal_description
            if goal_target_date is not None:
                payload[GoalConstants.KEY_GOAL_TARGET_DATE.value] = goal_target_date

            api_request = APIRequest(
                http_method=APIConstants.KEY_POST_METHOD.value,
                endpoint=endpoint,
                payload=payload,
                user_id=user_id,
            )
            
            response = api_request.send_request()

            return CreateGoalResponse(
                status=response.get(GoalConstants.KEY_STATUS.value),
            )
        except Exception as e:
            logger.error(f"Error in GoalDomain.create_goal: {str(e)}")
            raise

    def delete_goal(
        self,
        user_id: UUID,
        goal_id: UUID,
    ) -> DeleteGoalResponse:
        try:
            endpoint = f"/goal/{goal_id}"

            api_request = APIRequest(
                http_method=APIConstants.KEY_DELETE_METHOD.value,
                endpoint=endpoint,
                user_id=user_id,
            )

            response = api_request.send_request()

            return DeleteGoalResponse(
                status=response.get(GoalConstants.KEY_STATUS.value),
                goal_id=response.get(GoalConstants.KEY_GOAL_ID.value),
            )
        except Exception as e:
            logger.error(f"Error in GoalDomain.delete_goal: {str(e)}")
            raise

    def edit_goal(
        self,
        user_id: UUID,
        goal_id: UUID,
        goal_name: Optional[str],
        goal_description: Optional[str],
        goal_target_amount: Optional[int],
        goal_current_amount: Optional[int],
        goal_target_date: Optional[str] = None,
    ) -> EditGoalResponse:
        try:
            endpoint = f"/goal/{goal_id}"

            payload = {}

            if goal_name is not None:
                payload[GoalConstants.KEY_GOAL_NAME.value] = goal_name
            if goal_description is not None:
                payload[GoalConstants.KEY_GOAL_DESCRIPTION.value] = goal_description
            if goal_target_amount is not None:
                payload[GoalConstants.KEY_GOAL_TARGET_AMOUNT.value] = goal_target_amount
            if goal_current_amount is not None:
                payload[GoalConstants.KEY_GOAL_CURRENT_AMOUNT.value] = goal_current_amount
            if goal_target_date is not None:
                payload[GoalConstants.KEY_GOAL_TARGET_DATE.value] = goal_target_date

            api_request = APIRequest(
                http_method=APIConstants.KEY_PUT_METHOD.value,
                endpoint=endpoint,
                payload=payload,
                user_id=user_id,
            )
            response = api_request.send_request()

            return EditGoalResponse(
                status=response.get(GoalConstants.KEY_STATUS.value),
            )
        except Exception as e:
            logger.error(f"Error in GoalDomain.edit_goal: {str(e)}")
            raise

    def add_amount_to_goal(
        self,
        user_id: UUID,
        goal_id: UUID,
        amount_to_add: int,
    ) -> AddAmountToGoalResponse:
        try:
            endpoint = f"/goal/{goal_id}"

            payload = {
                GoalConstants.KEY_AMOUNT_TO_ADD.value: amount_to_add,
            }

            api_request = APIRequest(
                http_method=APIConstants.KEY_PATCH_METHOD.value,
                endpoint=endpoint,
                payload=payload,
                user_id=user_id,
            )

            response = api_request.send_request()

            return AddAmountToGoalResponse(
                status=response.get(GoalConstants.KEY_STATUS.value),
            )
        except Exception as e:
            logger.error(f"Error in GoalDomain.add_amount_to_goal: {str(e)}")
            raise
