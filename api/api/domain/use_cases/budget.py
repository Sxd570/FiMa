from shared.logger import Logger
from shared.Utility.generate_id import (
    generate_budget_id
)
from shared.Utility.period import (
    is_year,
    get_previous_period,
    get_period_range
)
from domain.database.budget import BudgetDatabase
from domain.models.io_models.budget_io_models import (
    GetBudgetOverviewPayload,
    GetBudgetDetailsPayload,
    GetBudgetOverviewDBRequest,
    GetBudgetsDBRequest,
    GetBudgetOverviewResponse,
    GetBudgetListResponse,
    BudgetDetail,
    GetBudgetPayload,
    GetBudgetDBRequest,
    EditBudgetDetailPayload,
    EditBudgetDetailDBRequest,
    DeleteBudgetDetailPayload,
    DeleteBudgetDetailDBRequest,
    CreateBudgetPayload,
    CreateBudgetDBRequest,
    EditBudgetResponse,
    DeleteBudgetResponse,
    CreateBudgetResponse
)
from domain.models.io_models.dashboard_io_models import (
    BudgetSpending,
    GetDashboardSpendingPayload,
    GetDashboardSpendingDBRequest,
    GetDashboardSpendingResponse
)
from domain.exceptions import BudgetNotFoundException

logger = Logger(__name__)


class BudgetUseCase:
    def __init__(self):
        self.budget_database = BudgetDatabase()

    def get_budget_overview(self, payload: GetBudgetOverviewPayload) -> GetBudgetOverviewResponse:
        log_context = {
            "layer": "use_case",
            "function": "get_budget_overview",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            db_request = GetBudgetOverviewDBRequest(
                user_id=payload.user_id,
                date=payload.date
            )

            total_budget = self.budget_database.get_total_budget(db_request=db_request)
            has_budgets = total_budget is not None
            budget_total_budget = total_budget if has_budgets else 0
            budget_total_spent = self.budget_database.get_total_spent(db_request=db_request)
            budget_near_limit_count = self.budget_database.get_near_limit_count(db_request=db_request)
            budget_over_limit_count = self.budget_database.get_over_limit_count(db_request=db_request)

            response = GetBudgetOverviewResponse(
                budget_total_budget=float(budget_total_budget),
                budget_total_spent=float(budget_total_spent),
                budget_near_limit_count=int(budget_near_limit_count),
                budget_over_limit_count=int(budget_over_limit_count),
                budget_remaining_amount=(
                    float(budget_total_budget) - float(budget_total_spent)
                    if has_budgets
                    else None
                ),
                budget_percentage_spent=(
                    (float(budget_total_spent) / float(budget_total_budget) * 100)
                    if budget_total_budget and budget_total_budget != 0
                    else None
                ),
                budget_date=payload.date
            )

            logger.debug("Response", {**log_context, "response": response})
            return response
        except Exception as e:
            logger.error(f"Error in get_budget_overview use case: {e}")
            raise e

    def get_budgets(self, payload: GetBudgetDetailsPayload) -> GetBudgetListResponse:
        log_context = {
            "layer": "use_case",
            "function": "get_budgets",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            page_number = payload.page_number if payload.page_number else 1
            page_size = payload.page_size if payload.page_size else 10
            offset = (page_number - 1) * page_size

            db_request = GetBudgetsDBRequest(
                user_id=payload.user_id,
                date=payload.date,
                limit=page_size + 1,
                offset=offset
            )

            db_response = self.budget_database.get_budgets(
                db_request=db_request
            )

            has_more = len(db_response.budgets) > page_size

            budgets_to_return = db_response.budgets[:page_size]

            response = GetBudgetListResponse(
                budgets=budgets_to_return,
                has_more=has_more
            )

            logger.debug("Response", {**log_context, "response": response})
            return response
        except Exception as e:
            logger.error(f"Error in get_budgets use case: {e}")
            raise e

    def get_budget_by_id(self, payload: GetBudgetPayload) -> BudgetDetail:
        log_context = {
            "layer": "use_case",
            "function": "get_budget_by_id",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            db_request = GetBudgetDBRequest(
                user_id=payload.user_id,
                budget_id=payload.budget_id
            )

            budget = self.budget_database.get_budget_by_id(
                db_request=db_request
            )

            allocated = budget.budget_allocated_amount
            spent = budget.budget_spent_amount
            budget.budget_remaining_amount = allocated - spent
            budget.budget_percentage_spent = spent / allocated * 100 if allocated != 0 else None

            logger.debug("Response", {**log_context, "response": budget})
            return budget
        except BudgetNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in get_budget_by_id use case: {e}")
            raise e

    def edit_budget_limit(self, payload: EditBudgetDetailPayload) -> EditBudgetResponse:
        log_context = {
            "layer": "use_case",
            "function": "edit_budget_limit",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            db_request = EditBudgetDetailDBRequest(
                budget_id=payload.budget_id,
                new_budget_limit=payload.new_budget_limit,
                user_id=payload.user_id
            )

            updated_budget_status = self.budget_database.edit_budget_limit(
                db_request=db_request
            )

            logger.debug("Response", {**log_context, "response": updated_budget_status})
            return updated_budget_status
        except BudgetNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in edit_budget_limit use case: {e}")
            raise e

    def delete_budget(self, payload: DeleteBudgetDetailPayload) -> DeleteBudgetResponse:
        log_context = {
            "layer": "use_case",
            "function": "delete_budget",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            db_request = DeleteBudgetDetailDBRequest(
                user_id=payload.user_id,
                budget_id=payload.budget_id
            )

            deleted_budget_status = self.budget_database.delete_budget(
                db_request=db_request
            )

            logger.debug("Response", {**log_context, "response": deleted_budget_status})
            return deleted_budget_status
        except BudgetNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in delete_budget use case: {e}")
            raise e

    def create_budget(self, payload: CreateBudgetPayload) -> CreateBudgetResponse:
        log_context = {
            "layer": "use_case",
            "function": "create_budget",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_id = payload.user_id
            budget_name = payload.name
            budget_allocated_amount = payload.budget_limit_amount
            budget_allocated_month = payload.month
            budget_description = payload.description

            budget_id = generate_budget_id(
                user_id=user_id,
                budget_name=budget_name,
                allocated_month=budget_allocated_month
            )

            db_request = CreateBudgetDBRequest(
                user_id=user_id,
                budget_id=budget_id,
                budget_name=budget_name,
                budget_description=budget_description,
                budget_allocated_amount=budget_allocated_amount,
                budget_allocated_month=budget_allocated_month,
            )

            created_budget_status = self.budget_database.create_budget(
                db_request=db_request
            )

            logger.debug("Response", {**log_context, "response": created_budget_status})
            return created_budget_status
        except Exception as e:
            logger.error(f"Error in create_budget use case: {e}")
            raise e

    def get_dashboard_spending(self, payload: GetDashboardSpendingPayload) -> GetDashboardSpendingResponse:
        log_context = {
            "layer": "use_case",
            "function": "get_dashboard_spending",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_id = payload.user_id
            period = payload.period
            
            previous_period = get_previous_period(period)
            by_month = is_year(period)

            from_date, to_date = get_period_range(period)
            previous_from_date, previous_to_date = get_period_range(previous_period)

            db_request = GetDashboardSpendingDBRequest(
                user_id=user_id,
                from_date=from_date,
                to_date=to_date,
                by_month=by_month
            )

            db_response = self.budget_database.get_dashboard_spending(
                db_request=db_request
            )

            previous_db_request = GetDashboardSpendingDBRequest(
                user_id=user_id,
                from_date=previous_from_date,
                to_date=previous_to_date,
                by_month=by_month
            )

            previous_db_response = self.budget_database.get_dashboard_spending(
                db_request=previous_db_request
            )

            budget_totals = {}
            for spending in db_response.spending:
                budget_name = spending.budget_name
                budget_totals[budget_name] = budget_totals.get(budget_name, 0) + spending.amount

            budgets = [
                BudgetSpending(
                    budget_name=budget_name,
                    amount=amount
                ) for budget_name, amount in budget_totals.items()
            ]
            budgets.sort(key=lambda budget: budget.amount, reverse=True)

            response = GetDashboardSpendingResponse(
                period=period,
                previous_period=previous_period,
                spending=db_response.spending,
                previous_spending=previous_db_response.spending,
                budgets=budgets
            )

            logger.debug("Response", {**log_context, "response": response})
            return response
        except Exception as e:
            logger.error(f"Error in get_dashboard_spending use case: {e}")
            raise e
