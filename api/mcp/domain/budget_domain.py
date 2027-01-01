from typing import Optional
from uuid import UUID

from constants import APIConstants, BudgetConstants
from models.budget_models import (
    GetBudgetOverviewResponse,
    GetBudgetsResponse,
    BudgetSummary,
    EditBudgetLimitResponse,
    DeleteBudgetResponse,
    CreateBudgetResponse,
    BudgetDetail,
)
from utils.api_request import APIRequest
from utils.logger import Logger


logger = Logger(__name__)


class BudgetDomain:
    """
    Domain layer for budget-related MCP tools.

    Each method calls the downstream API directly via APIRequest and maps
    the response into the appropriate Pydantic model.
    """

    def get_budget_overview(
        self,
        user_id: UUID,
        budget_month: str,
    ) -> GetBudgetOverviewResponse:
        try:
            endpoint = "/budget/overview"

            params = {
                BudgetConstants.KEY_BUDGET_MONTH_QUERY.value: budget_month
            }

            api_request = APIRequest(
                http_method=APIConstants.KEY_GET_METHOD.value,
                endpoint=endpoint,
                params=params,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            return GetBudgetOverviewResponse(
                budget_total_budget=response_data.get(BudgetConstants.KEY_BUDGET_TOTAL_BUDGET.value),
                budget_total_spent=response_data.get(BudgetConstants.KEY_BUDGET_TOTAL_SPENT.value),
                budget_near_limit_count=response_data.get(BudgetConstants.KEY_BUDGET_NEAR_LIMIT_COUNT.value),
                budget_over_limit_count=response_data.get(BudgetConstants.KEY_BUDGET_OVER_LIMIT_COUNT.value),
                budget_remaining_amount=response_data.get(BudgetConstants.KEY_BUDGET_REMAINING_AMOUNT.value),
                budget_percentage_spent=response_data.get(BudgetConstants.KEY_BUDGET_PERCENTAGE_SPENT.value),
                budget_date=response_data.get(BudgetConstants.KEY_BUDGET_DATE.value),
            )
        except Exception as e:
            logger.error(f"Error in BudgetDomain.get_budget_overview: {str(e)}")
            raise

    def get_budgets(
        self,
        user_id: UUID,
        budget_month: str,
        page_number: int = 1,
        page_size: int = 10,
    ) -> GetBudgetsResponse:
        try:
            endpoint = "/budget"

            params = {
                BudgetConstants.KEY_BUDGET_MONTH_QUERY.value: budget_month,
                BudgetConstants.KEY_PAGE_NUMBER.value: page_number,
                BudgetConstants.KEY_PAGE_SIZE.value: page_size,
            }

            api_request = APIRequest(
                http_method=APIConstants.KEY_GET_METHOD.value,
                endpoint=endpoint,
                params=params,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            budgets = [
                BudgetSummary(
                    budget_id=item.get(BudgetConstants.KEY_BUDGET_ID.value),
                    budget_name=item.get(BudgetConstants.KEY_BUDGET_NAME.value),
                )
                for item in response_data.get(BudgetConstants.KEY_BUDGETS.value) or []
            ]

            return GetBudgetsResponse(
                budgets=budgets,
                has_more=response_data.get(BudgetConstants.KEY_HAS_MORE.value),
            )
        except Exception as e:
            logger.error(f"Error in BudgetDomain.get_budgets: {str(e)}")
            raise

    def get_budget_by_id(
        self,
        user_id: UUID,
        budget_id: UUID,
    ) -> BudgetDetail:
        try:
            endpoint = f"/budget/{budget_id}"

            api_request = APIRequest(
                http_method=APIConstants.KEY_GET_METHOD.value,
                endpoint=endpoint,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            return BudgetDetail(
                budget_id=response_data.get(BudgetConstants.KEY_BUDGET_ID.value),
                budget_name=response_data.get(BudgetConstants.KEY_BUDGET_NAME.value),
                budget_allocated_amount=response_data.get(BudgetConstants.KEY_BUDGET_ALLOCATED_AMOUNT.value),
                budget_spent_amount=response_data.get(BudgetConstants.KEY_BUDGET_SPENT_AMOUNT.value),
                budget_allocated_month=response_data.get(BudgetConstants.KEY_BUDGET_ALLOCATED_MONTH.value),
                budget_remaining_amount=response_data.get(BudgetConstants.KEY_BUDGET_REMAINING_AMOUNT.value),
                is_limit_reached=response_data.get(BudgetConstants.KEY_IS_LIMIT_REACHED.value),
                is_over_limit=response_data.get(BudgetConstants.KEY_IS_OVER_LIMIT.value),
                budget_percentage_spent=response_data.get(BudgetConstants.KEY_BUDGET_PERCENTAGE_SPENT.value),
            )
        except Exception as e:
            logger.error(f"Error in BudgetDomain.get_budget_by_id: {str(e)}")
            raise

    def edit_budget_limit(
        self,
        user_id: UUID,
        budget_id: UUID,
        new_budget_limit: int,
    ) -> EditBudgetLimitResponse:
        try:
            endpoint = f"/budget/{budget_id}"

            payload = {
                BudgetConstants.KEY_NEW_BUDGET_LIMIT.value: new_budget_limit,
            }

            api_request = APIRequest(
                http_method=APIConstants.KEY_PATCH_METHOD.value,
                endpoint=endpoint,
                payload=payload,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            return EditBudgetLimitResponse(
                message=response_data.get(BudgetConstants.KEY_MESSAGE.value),
            )
        except Exception as e:
            logger.error(f"Error in BudgetDomain.edit_budget_limit: {str(e)}")
            raise

    def delete_budget(
        self,
        user_id: UUID,
        budget_id: UUID,
    ) -> DeleteBudgetResponse:
        try:
            endpoint = f"/budget/{budget_id}"

            api_request = APIRequest(
                http_method=APIConstants.KEY_DELETE_METHOD.value,
                endpoint=endpoint,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            return DeleteBudgetResponse(
                message=response_data.get(BudgetConstants.KEY_MESSAGE.value),
            )
        except Exception as e:
            logger.error(f"Error in BudgetDomain.delete_budget: {str(e)}")
            raise

    def create_budget(
        self,
        user_id: UUID,
        budget_limit: int,
        budget_name: str,
        budget_month: str,
        description: Optional[str],
    ) -> CreateBudgetResponse:
        try:
            endpoint = "/budget"

            payload = {
                BudgetConstants.KEY_BUDGET_LIMIT.value: budget_limit,
                BudgetConstants.KEY_BUDGET_NAME.value: budget_name,
                BudgetConstants.KEY_BUDGET_MONTH.value: budget_month,
            }
            if description is not None:
                payload[BudgetConstants.KEY_DESCRIPTION.value] = description

            api_request = APIRequest(
                http_method=APIConstants.KEY_POST_METHOD.value,
                endpoint=endpoint,
                payload=payload,
                user_id=user_id,
            )

            response_data = api_request.send_request()
            
            return CreateBudgetResponse(
                message=response_data.get(BudgetConstants.KEY_MESSAGE.value),
                budget_id=response_data.get(BudgetConstants.KEY_BUDGET_ID.value),
            )
        except Exception as e:
            logger.error(f"Error in BudgetDomain.create_budget: {str(e)}")
            raise
