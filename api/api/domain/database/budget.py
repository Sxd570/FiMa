from sqlalchemy import *
from shared.logger import Logger
from domain.interfaces.budget_interface import BudgetInterface
from domain.models.io_models.budget_io_models import (
    GetBudgetOverviewDBRequest,
    GetBudgetsDBRequest,
    GetBudgetsDBResponse,
    BudgetSummary,
    BudgetDetail,
    GetBudgetDBRequest,
    EditBudgetDetailDBRequest,
    DeleteBudgetDetailDBRequest,
    CreateBudgetDBRequest,
    UpdateAmountInBudgetDBRequest,
    EditBudgetResponse,
    DeleteBudgetResponse,
    CreateBudgetResponse
)
from domain.models.io_models.dashboard_io_models import (
    SpendingDetail,
    GetDashboardSpendingDBRequest,
    GetDashboardSpendingDBResponse
)
from constants import TransactionType
from domain.models.tables.budget import Budget
from domain.models.tables.transaction import Transaction
from domain.models.tables.user import User
from domain.exceptions import (
    BudgetNotFoundException,
    BudgetAlreadyExistsException,
    BudgetHasTransactionsException,
    UserNotFoundException
)
from shared.Utility.db_base import MySQLDatabase
logger = Logger(__name__)


_mysql_db_session = MySQLDatabase()


class BudgetDatabase(BudgetInterface):
    def __init__(self):
        self.mysql_db = _mysql_db_session
        self.db_session = None
        self.user_id = None

    def get_total_budget(self, db_request: GetBudgetOverviewDBRequest) -> int:
        log_context = {
            "layer": "database",
            "function": "get_total_budget",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.date = db_request.date

                filter_group = [
                    Budget.user_id == self.user_id,
                    Budget.budget_allocated_month == self.date
                ]

                self.total_budget = self.db_session.query(
                    func.sum(
                        Budget.budget_allocated_amount
                    )
                ).filter(
                    *filter_group
                ).scalar()

                response = self.total_budget

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error in get_total_budget: {e}")
            raise e

    def get_total_spent(self, db_request: GetBudgetOverviewDBRequest) -> int:
        log_context = {
            "layer": "database",
            "function": "get_total_spent",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.date = db_request.date

                filter_group = [
                    Budget.user_id == self.user_id,
                    Budget.budget_allocated_month == self.date
                ]

                self.total_fund_allocated = self.db_session.query(
                    func.sum(
                        Budget.budget_spent_amount
                    )
                ).filter(
                    *filter_group
                ).scalar()

                if self.total_fund_allocated is None:
                    self.total_fund_allocated = 0

                response = self.total_fund_allocated

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error in get_total_spent: {e}")
            raise e

    def get_near_limit_count(self, db_request: GetBudgetOverviewDBRequest) -> int:
        log_context = {
            "layer": "database",
            "function": "get_near_limit_count",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.date = db_request.date

                filter_group = [
                    Budget.user_id == self.user_id,
                    Budget.budget_allocated_month == self.date,
                    Budget.is_budget_limit_reached == True,
                    Budget.is_budget_over_limit == False
                ]

                near_limit_count = self.db_session.query(
                    func.count(Budget.budget_id)
                    ).filter(
                        *filter_group
                    ).scalar()

                if not near_limit_count:
                    near_limit_count = 0

                logger.debug("Response", {**log_context, "response": near_limit_count})
                return near_limit_count
        except Exception as e:
            logger.error(f"Error in get_near_limit_count: {e}")
            raise e

    def get_over_limit_count(self, db_request: GetBudgetOverviewDBRequest) -> int:
        log_context = {
            "layer": "database",
            "function": "get_over_limit_count",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.date = db_request.date

                filter_group = [
                    Budget.user_id == self.user_id,
                    Budget.budget_allocated_month == self.date,
                    Budget.is_budget_over_limit == True
                ]

                over_limit_count = self.db_session.query(
                    func.count(Budget.budget_id)
                    ).filter(
                        *filter_group
                    ).scalar()

                if over_limit_count is None:
                    over_limit_count = 0

                logger.debug("Response", {**log_context, "response": over_limit_count})
                return over_limit_count
        except Exception as e:
            logger.error(f"Error in get_over_limit_count: {e}")
            raise e

    def get_budgets(self, db_request: GetBudgetsDBRequest) -> GetBudgetsDBResponse:
        log_context = {
            "layer": "database",
            "function": "get_budgets",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.date = db_request.date

                filter_group = [
                    Budget.user_id == self.user_id,
                    Budget.budget_allocated_month == self.date
                ]

                query = self.db_session.query(
                    Budget.budget_id,
                    Budget.budget_name
                ).filter(
                    *filter_group
                ).order_by(
                    Budget.budget_name,
                    Budget.budget_id
                )

                if db_request.limit:
                    query = query.limit(db_request.limit)

                if db_request.offset:
                    query = query.offset(db_request.offset)

                db_response = query.all()

                response = GetBudgetsDBResponse(
                    budgets=[
                        BudgetSummary(
                            budget_id=budget_id,
                            budget_name=budget_name
                        ) for (
                            budget_id,
                            budget_name
                        ) in db_response
                    ]
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error in get_budgets: {e}")
            raise e

    def get_budget_by_id(self, db_request: GetBudgetDBRequest) -> BudgetDetail:
        log_context = {
            "layer": "database",
            "function": "get_budget_by_id",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.budget_id = db_request.budget_id

                filter_group = [
                    Budget.budget_id == self.budget_id,
                    Budget.user_id == self.user_id
                ]

                budget = self.db_session.query(
                    Budget
                ).filter(
                    *filter_group
                ).first()

                if not budget:
                    raise BudgetNotFoundException(detail="Budget not found.")

                response = BudgetDetail(
                    budget_id=budget.budget_id,
                    budget_name=budget.budget_name,
                    budget_allocated_amount=budget.budget_allocated_amount,
                    budget_spent_amount=budget.budget_spent_amount,
                    budget_allocated_month=budget.budget_allocated_month,
                    is_limit_reached=budget.is_budget_limit_reached,
                    is_over_limit=budget.is_budget_over_limit
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except BudgetNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in get_budget_by_id: {e}")
            raise e

    def edit_budget_limit(self, db_request: EditBudgetDetailDBRequest) -> EditBudgetResponse:
        log_context = {
            "layer": "database",
            "function": "edit_budget_limit",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.budget_id = db_request.budget_id
                self.new_budget_limit = db_request.new_budget_limit

                filter_group = [
                    Budget.budget_id == self.budget_id,
                    Budget.user_id == self.user_id
                ]

                budget_detail = self.db_session.query(
                    Budget
                ).filter(
                    *filter_group
                ).with_for_update().first()

                if not budget_detail:
                    raise BudgetNotFoundException(detail="Budget not found to edit.")

                budget_detail.budget_allocated_amount = self.new_budget_limit

                budget_detail.refresh_limit_flags()

                self.db_session.commit()

                response = EditBudgetResponse(
                    message="Budget limit updated successfully.",
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error in edit_budget_limit: {e}")
            raise e

    def delete_budget(self, db_request: DeleteBudgetDetailDBRequest) -> DeleteBudgetResponse:
        log_context = {
            "layer": "database",
            "function": "delete_budget",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.budget_id = db_request.budget_id

                filter_group = [
                    Budget.budget_id == self.budget_id,
                    Budget.user_id == self.user_id
                ]

                budget_detail = self.db_session.query(
                    Budget
                    ).filter(
                        *filter_group
                    ).with_for_update().first()

                if not budget_detail:
                    raise BudgetNotFoundException(detail="Budget not found to delete.")

                linked_transaction = self.db_session.query(
                    Transaction.transaction_id
                ).filter(
                    Transaction.budget_id == self.budget_id
                ).first()

                if linked_transaction:
                    raise BudgetHasTransactionsException(detail="Budget cannot be deleted because there are transaction entries related to this budget.")

                self.db_session.delete(budget_detail)
                self.db_session.commit()

                response = DeleteBudgetResponse(
                    message="Budget deleted successfully.",
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except (BudgetNotFoundException, BudgetHasTransactionsException) as e:
            raise e
        except Exception as e:
            logger.error(f"Error in delete_budget: {e}")
            raise e

    def create_budget(self, db_request: CreateBudgetDBRequest) -> CreateBudgetResponse:
        log_context = {
            "layer": "database",
            "function": "create_budget",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                user_id = db_request.user_id
                budget_id = db_request.budget_id
                budget_name = db_request.budget_name
                budget_allocated_amount = db_request.budget_allocated_amount
                budget_allocated_month = db_request.budget_allocated_month
                budget_description = db_request.budget_description

                # Locking the user row stops two requests from creating the same budget at once
                user = self.db_session.query(
                    User
                ).filter(
                    User.user_id == user_id
                ).with_for_update().first()

                if not user:
                    raise UserNotFoundException(detail="User not found.")

                filter_group = [
                    Budget.user_id == user_id,
                    Budget.budget_allocated_month == budget_allocated_month,
                    Budget.budget_name == budget_name
                ]

                existing_budget = self.db_session.query(
                    Budget.budget_id
                ).filter(
                    *filter_group
                ).first()

                if existing_budget:
                    raise BudgetAlreadyExistsException(detail="A budget with this name already exists for this month.")

                new_budget = Budget(
                    user_id=user_id,
                    budget_id=budget_id,
                    budget_name=budget_name,
                    budget_description=budget_description,
                    budget_allocated_amount=budget_allocated_amount,
                    budget_allocated_month=budget_allocated_month,
                    budget_spent_amount=0,
                    is_budget_limit_reached=False,
                    is_budget_over_limit=False
                )

                self.db_session.add(new_budget)
                self.db_session.commit()

                response = CreateBudgetResponse(
                    message="Budget created successfully.",
                    budget_id=budget_id
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except (BudgetAlreadyExistsException, UserNotFoundException) as e:
            raise e
        except Exception as e:
            logger.error(f"Error in create_budget: {e}")
            raise e

    def update_amount_in_budget(self, db_request: UpdateAmountInBudgetDBRequest) -> dict:
        log_context = {
            "layer": "database",
            "function": "update_amount_in_budget",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                user_id = db_request.user_id
                budget_id = db_request.budget_id
                amount_to_add = db_request.amount_to_add

                filter_group = [
                    Budget.budget_id == budget_id,
                    Budget.user_id == user_id
                ]

                # The row stays locked until the commit, so parallel expenses queue up
                budget_detail = self.db_session.query(
                    Budget
                ).filter(
                    *filter_group
                ).with_for_update().first()

                if not budget_detail:
                    raise BudgetNotFoundException(detail="Budget not found.")

                # Add the new amount to spent amount
                budget_detail.budget_spent_amount += amount_to_add

                budget_detail.refresh_limit_flags()

                self.db_session.commit()

                response = {
                    "message": "Budget amount updated successfully.",
                }

                logger.debug("Response", {**log_context, "response": response})
                return response
        except BudgetNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in update amount in budget function: {e}")
            raise e

    def get_dashboard_spending(self, db_request: GetDashboardSpendingDBRequest) -> GetDashboardSpendingDBResponse:
        log_context = {
            "layer": "database",
            "function": "get_dashboard_spending",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id

                filter_group = [
                    Transaction.user_id == self.user_id,
                    Transaction.transaction_type == TransactionType.EXPENSE.value,
                    Transaction.transaction_date >= db_request.from_date,
                    Transaction.transaction_date <= db_request.to_date
                ]

                # The first 7 characters of a date are its month, the first 10 its day
                spending_date = func.left(
                    Transaction.transaction_date,
                    7 if db_request.by_month else 10
                ).label("spending_date")

                results = self.db_session.query(
                    spending_date,
                    Budget.budget_name,
                    func.sum(Transaction.transaction_amount)
                ).outerjoin(
                    Budget,
                    and_(
                        Transaction.budget_id == Budget.budget_id,
                        Transaction.user_id == Budget.user_id
                    )
                ).filter(
                    *filter_group
                ).group_by(
                    text("spending_date"),
                    Budget.budget_name
                ).order_by(
                    text("spending_date"),
                    Budget.budget_name
                ).all()

                response = GetDashboardSpendingDBResponse(
                    spending=[
                        SpendingDetail(
                            date=date,
                            budget_name=budget_name,
                            amount=amount
                        ) for (
                            date,
                            budget_name,
                            amount
                        ) in results
                    ]
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error in get_dashboard_spending: {e}")
            raise e
