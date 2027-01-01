from datetime import datetime
from shared.logger import Logger
from constants import TransactionType
from shared.Utility.generate_id import generate_transaction_id
from shared.Utility.period import (
    get_previous_period,
    get_period_range,
    get_period_length,
    get_period_progress
)
from domain.database.transaction import TransactionDatabase
from domain.database.budget import BudgetDatabase
from domain.models.io_models.budget_io_models import (
    UpdateAmountInBudgetDBRequest,
    GetBudgetDBRequest
)
from domain.models.io_models.transaction_io_models import (
    GetTransactionPayload,
    GetTransactionDBRequest,
    GetTransactionResponse,
    TransactionDetail,
    CreateTransactionPayload,
    CreateTransactionDBRequest,
    CreateTransactionResponse,
    GetTransactionByIdDBRequest,
    BudgetAmountChange,
    UpdateTransactionPayload,
    UpdateTransactionDBRequest,
    UpdateTransactionResponse,
    DeleteTransactionPayload,
    DeleteTransactionDBRequest,
    DeleteTransactionResponse
)
from domain.models.io_models.dashboard_io_models import (
    DashboardTransactionSort,
    GetDashboardOverviewPayload,
    GetDashboardOverviewResponse,
    GetDashboardTotalsDBRequest,
    GetDashboardTransactionsPayload,
    GetDashboardTransactionsDBRequest,
    GetDashboardTransactionsResponse
)
from domain.exceptions import (
    TransactionNotFoundException,
    TransactionChangedException,
    BudgetNotFoundException,
    BudgetRequiredException,
    UserNotFoundException
)

logger = Logger(__name__)


class TransactionUseCase:
    def __init__(self):
        self.transaction_database = TransactionDatabase()
        self.budget_database = BudgetDatabase()

    def get_transactions(self, payload: GetTransactionPayload) -> GetTransactionResponse:
        log_context = {
            "layer": "use_case",
            "function": "get_transactions",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_id = payload.user_id

            filters = {}
            if payload.from_date:
                filters["from_date"] = payload.from_date

            if payload.to_date:
                filters["to_date"] = payload.to_date

            if payload.budget_id:
                filters["budget_id"] = payload.budget_id

            if payload.transaction_type:
                filters["transaction_type"] = payload.transaction_type

            page_number = payload.page_number if payload.page_number else 1
            page_size = payload.page_size if payload.page_size else 10
            offset = (page_number - 1) * page_size

            db_request = GetTransactionDBRequest(
                user_id=user_id,
                filters=filters,
                limit=page_size + 1,
                offset=offset
            )

            transactions_data = self.transaction_database.get_transactions(
                db_request=db_request
            )

            has_more = len(transactions_data.transactions) > page_size
            transactions_to_return = transactions_data.transactions[:page_size]

            transaction_details = GetTransactionResponse(
                transactions=[
                    TransactionDetail(
                        transaction_id=transaction.transaction_id,
                        transaction_type=transaction.transaction_type,
                        transaction_info=transaction.transaction_info,
                        transaction_amount=float(transaction.transaction_amount),
                        transaction_date=transaction.transaction_date,
                        budget_id=transaction.budget_id,
                        budget_name=transaction.budget_name
                    ) for transaction in transactions_to_return
                ],
                has_more=has_more
            )

            logger.debug("Response", {**log_context, "response": transaction_details})
            return transaction_details
        except TransactionNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in get_transactions use case: {e}")
            raise e

    def create_transaction(self, payload: CreateTransactionPayload) -> CreateTransactionResponse:
        log_context = {
            "layer": "use_case",
            "function": "create_transaction",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_id = payload.user_id
            budget_id = payload.budget_id
            transaction_type = payload.transaction_type
            transaction_info = payload.transaction_info
            transaction_amount = payload.transaction_amount
            transaction_date = payload.transaction_date

            transaction_id = generate_transaction_id(
                user_id=user_id,
                budget_id=budget_id,
                transaction_type=transaction_type,
                transaction_date=transaction_date,
                amount=transaction_amount
            )

            db_request = CreateTransactionDBRequest(
                user_id=user_id,
                transaction_id=transaction_id,
                budget_id=budget_id,
                transaction_type=transaction_type,
                transaction_info=transaction_info,
                transaction_amount=transaction_amount,
                transaction_date=transaction_date
            )

            if budget_id:
                budget_db_request = GetBudgetDBRequest(
                    user_id=user_id,
                    budget_id=budget_id
                )

                self.budget_database.get_budget_by_id(
                    db_request=budget_db_request
                )

            if transaction_type == TransactionType.EXPENSE.value:
                budget_db_request = UpdateAmountInBudgetDBRequest(
                    user_id=user_id,
                    budget_id=budget_id,
                    amount_to_add=transaction_amount
                )

                self.budget_database.update_amount_in_budget(
                    db_request=budget_db_request
                )

            create_transaction_response = self.transaction_database.create_transaction(
                db_request=db_request
            )

            logger.debug("Response", {**log_context, "response": create_transaction_response})
            return create_transaction_response
        except (TransactionNotFoundException, BudgetNotFoundException, UserNotFoundException) as e:
            raise e
        except Exception as e:
            logger.error(f"Error in create_transaction use case: {e}")
            raise e

    def update_transaction(self, payload: UpdateTransactionPayload) -> UpdateTransactionResponse:
        log_context = {
            "layer": "use_case",
            "function": "update_transaction",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_id = payload.user_id
            transaction_id = payload.transaction_id

            transaction_db_request = GetTransactionByIdDBRequest(
                user_id=user_id,
                transaction_id=transaction_id
            )

            current_transaction = self.transaction_database.get_transaction_by_id(
                db_request=transaction_db_request
            )

            budget_id = payload.budget_id or current_transaction.budget_id
            transaction_type = payload.transaction_type or current_transaction.transaction_type
            transaction_amount = payload.transaction_amount or current_transaction.transaction_amount

            if transaction_type == TransactionType.EXPENSE.value and not budget_id:
                raise BudgetRequiredException()

            if payload.budget_id:
                budget_db_request = GetBudgetDBRequest(
                    user_id=user_id,
                    budget_id=payload.budget_id
                )

                self.budget_database.get_budget_by_id(
                    db_request=budget_db_request
                )

            budget_changes = []

            if current_transaction.transaction_type == TransactionType.EXPENSE.value and current_transaction.budget_id:
                budget_changes.append(
                    BudgetAmountChange(
                        budget_id=current_transaction.budget_id,
                        amount_to_add=-current_transaction.transaction_amount
                    )
                )

            if transaction_type == TransactionType.EXPENSE.value:
                budget_changes.append(
                    BudgetAmountChange(
                        budget_id=budget_id,
                        amount_to_add=transaction_amount
                    )
                )

            db_request = UpdateTransactionDBRequest(
                user_id=user_id,
                current_transaction=current_transaction,
                budget_id=payload.budget_id,
                transaction_type=payload.transaction_type,
                transaction_info=payload.transaction_info,
                transaction_amount=payload.transaction_amount,
                transaction_date=payload.transaction_date,
                budget_changes=budget_changes
            )

            response = self.transaction_database.update_transaction(
                db_request=db_request
            )

            logger.debug("Response", {**log_context, "response": response})
            return response
        except (
            TransactionNotFoundException,
            TransactionChangedException,
            BudgetNotFoundException,
            BudgetRequiredException
        ) as e:
            raise e
        except Exception as e:
            logger.error(f"Error in update_transaction use case: {e}")
            raise e

    def delete_transaction(self, payload: DeleteTransactionPayload) -> DeleteTransactionResponse:
        log_context = {
            "layer": "use_case",
            "function": "delete_transaction",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_id = payload.user_id
            transaction_id = payload.transaction_id

            transaction_db_request = GetTransactionByIdDBRequest(
                user_id=user_id,
                transaction_id=transaction_id
            )

            current_transaction = self.transaction_database.get_transaction_by_id(
                db_request=transaction_db_request
            )

            budget_changes = []

            if current_transaction.transaction_type == TransactionType.EXPENSE.value and current_transaction.budget_id:
                budget_changes.append(
                    BudgetAmountChange(
                        budget_id=current_transaction.budget_id,
                        amount_to_add=-current_transaction.transaction_amount
                    )
                )

            db_request = DeleteTransactionDBRequest(
                user_id=user_id,
                current_transaction=current_transaction,
                budget_changes=budget_changes
            )

            response = self.transaction_database.delete_transaction(
                db_request=db_request
            )

            logger.debug("Response", {**log_context, "response": response})
            return response
        except (TransactionNotFoundException, TransactionChangedException, BudgetNotFoundException) as e:
            raise e
        except Exception as e:
            logger.error(f"Error in delete_transaction use case: {e}")
            raise e

    def get_dashboard_overview(self, payload: GetDashboardOverviewPayload) -> GetDashboardOverviewResponse:
        log_context = {
            "layer": "use_case",
            "function": "get_dashboard_overview",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_id = payload.user_id
            period = payload.period
            previous_period = get_previous_period(period)

            from_date, to_date = get_period_range(period)
            previous_from_date, previous_to_date = get_period_range(previous_period)
            days_or_months_passed, previous_to_date_so_far = get_period_progress(period, datetime.now())

            current_totals_db_request = GetDashboardTotalsDBRequest(
                user_id=user_id,
                from_date=from_date,
                to_date=to_date
            )

            current_totals = self.transaction_database.get_dashboard_totals(
                db_request=current_totals_db_request
            )

            previous_totals_so_far_db_request = GetDashboardTotalsDBRequest(
                user_id=user_id,
                from_date=previous_from_date,
                to_date=previous_to_date_so_far
            )

            previous_totals_so_far = self.transaction_database.get_dashboard_totals(
                db_request=previous_totals_so_far_db_request
            )

            previous_full_totals_db_request = GetDashboardTotalsDBRequest(
                user_id=user_id,
                from_date=previous_from_date,
                to_date=previous_to_date
            )

            previous_full_totals = self.transaction_database.get_dashboard_totals(
                db_request=previous_full_totals_db_request
            )

            total_spent = current_totals.total_spent
            total_earned = current_totals.total_earned
            total_saved = total_earned - total_spent
            average_spent = total_spent / days_or_months_passed if days_or_months_passed else 0
            previous_average_spent = previous_full_totals.total_spent / get_period_length(previous_period)

            response = GetDashboardOverviewResponse(
                period=period,
                previous_period=previous_period,
                total_spent=total_spent,
                total_earned=total_earned,
                total_saved=total_saved,
                average_spent=average_spent,
                previous_total_spent=previous_totals_so_far.total_spent,
                previous_total_earned=previous_totals_so_far.total_earned,
                previous_average_spent=previous_average_spent
            )

            logger.debug("Response", {**log_context, "response": response})
            return response
        except Exception as e:
            logger.error(f"Error in get_dashboard_overview use case: {e}")
            raise e

    def get_dashboard_transactions(self, payload: GetDashboardTransactionsPayload) -> GetDashboardTransactionsResponse:
        log_context = {
            "layer": "use_case",
            "function": "get_dashboard_transactions",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            from_date, to_date = get_period_range(payload.period)

            filters = {
                "from_date": from_date,
                "to_date": to_date
            }

            if payload.sort == DashboardTransactionSort.HIGHEST.value:
                filters["transaction_type"] = TransactionType.EXPENSE.value

            db_request = GetDashboardTransactionsDBRequest(
                user_id=payload.user_id,
                filters=filters,
                sort=payload.sort,
                limit=payload.limit
            )

            db_response = self.transaction_database.get_dashboard_transactions(
                db_request=db_request
            )

            response = GetDashboardTransactionsResponse(
                transactions=db_response.transactions
            )

            logger.debug("Response", {**log_context, "response": response})
            return response
        except Exception as e:
            logger.error(f"Error in get_dashboard_transactions use case: {e}")
            raise e
