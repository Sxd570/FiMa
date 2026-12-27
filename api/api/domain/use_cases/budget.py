from shared.logger import Logger
from shared.Utility.generate_id import (
    generate_budget_id
)
from domain.database.budget import BudgetDatabase
from domain.models.io_models.budget_io_models import (
    GetBudgetOverviewPayload,
    GetBudgetDetailsPayload,
    GetBudgetOverviewDBRequest,
    GetBudgetDetailsDBRequest,
    GetBudgetOverviewResponse,
    GetBudgetListResponse,
    BudgetSummary,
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
from domain.exceptions import BudgetNotFoundException

logger = Logger(__name__)



class BudgetUseCase:
    def __init__(self):
        self.budget_database = None
        self.user_id = None
        self.date = None
        self.budget_total_budget = 0
        self.budget_total_spent = 0
        self.budget_near_limit_count = 0
        self.budget_over_limit_count = 0

    def get_budget_overview(self, payload: GetBudgetOverviewPayload) -> GetBudgetOverviewResponse:
        log_context = {
            "layer": "use_case",
            "function": "get_budget_overview",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            self.budget_database = BudgetDatabase()
            self.user_id = payload.user_id
            self.date = payload.date

            db_request = GetBudgetOverviewDBRequest(
                user_id=self.user_id,
                date=self.date
            )

            self.budget_total_budget = self.budget_database.get_total_budget(db_request=db_request)
            self.budget_total_spent = self.budget_database.get_total_spent(db_request=db_request)
            self.budget_near_limit_count = self.budget_database.get_near_limit_count(db_request=db_request)
            self.budget_over_limit_count = self.budget_database.get_over_limit_count(db_request=db_request)

            response = GetBudgetOverviewResponse(
                budget_total_budget=float(self.budget_total_budget),
                budget_total_spent=float(self.budget_total_spent),
                budget_near_limit_count=int(self.budget_near_limit_count),
                budget_over_limit_count=int(self.budget_over_limit_count),
                budget_remaining_amount=(
                    float(self.budget_total_budget) - float(self.budget_total_spent)
                    if self.budget_total_budget
                    else None
                ),
                budget_percentage_spent=(
                    (float(self.budget_total_spent) / float(self.budget_total_budget) * 100)
                    if self.budget_total_budget and self.budget_total_budget != 0
                    else None
                ),
                budget_date=self.date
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
            self.budget_database = BudgetDatabase()
            self.user_id = payload.user_id
            self.date = payload.date

            page_number = payload.page_number if payload.page_number else 1
            page_size = payload.page_size if payload.page_size else 10
            offset = (page_number - 1) * page_size

            # Fetch one extra record to determine has_more
            db_request = GetBudgetDetailsDBRequest(
                user_id=self.user_id,
                date=self.date,
                limit=page_size + 1,
                offset=offset
            )

            budget_details = self.budget_database.get_budget_details(db_request=db_request)

            # Check if there are more records
            has_more = len(budget_details.budget_details) > page_size
            
            # Return only the requested page size
            details_to_return = budget_details.budget_details[:page_size]

            response = GetBudgetListResponse(
                budgets=[
                    BudgetSummary(budget_id=detail.budget_id, budget_name=detail.budget_name)
                    for detail in details_to_return
                ],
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
            self.budget_database = BudgetDatabase()

            self.user_id = payload.user_id
            self.budget_id = payload.budget_id

            db_request = GetBudgetDBRequest(
                user_id=self.user_id,
                budget_id=self.budget_id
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
            self.budget_database = BudgetDatabase()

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
            self.budget_database = BudgetDatabase()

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
            self.budget_database = BudgetDatabase()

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