from shared.logger import Logger
from sqlalchemy import and_, func
from constants import TransactionType
from domain.interfaces.transaction_interface import TransactionInterface
from domain.models.tables.transaction import Transaction
from domain.models.tables.budget import Budget
from domain.models.tables.user import User
from shared.Utility.db_base import MySQLDatabase
from domain.models.io_models.transaction_io_models import (
    TransactionDetail,
    GetTransactionDBRequest,
    GetTransactionDBResponse,
    CreateTransactionDBRequest,
    CreateTransactionResponse
)
from domain.models.io_models.dashboard_io_models import (
    DashboardTransactionSort,
    GetDashboardTotalsDBRequest,
    GetDashboardTotalsDBResponse,
    GetDashboardTransactionsDBRequest,
    GetDashboardTransactionsDBResponse
)
from domain.exceptions import TransactionNotFoundException, UserNotFoundException

logger = Logger(__name__)

_mysql_db_session = MySQLDatabase()


class TransactionDatabase(TransactionInterface):
    def __init__(self):
        self.mysql_db = _mysql_db_session
        self.db_session = None
        self.user_id = None

    @staticmethod
    def format_filters(filters: dict):
        formatted_filters = []
        for key, value in filters.items():
            if key == "from_date":
                # Filter for date >= from_date
                formatted_filters.append(getattr(Transaction, "transaction_date") >= value)
            elif key == "to_date":
                # Filter for date <= to_date
                formatted_filters.append(getattr(Transaction, "transaction_date") <= value)
            elif isinstance(value, list):
                formatted_filters.append(getattr(Transaction, key).in_(value))
            else:
                formatted_filters.append(getattr(Transaction, key) == value)

        return formatted_filters

    def get_transactions(self, db_request: GetTransactionDBRequest) -> GetTransactionDBResponse:
        log_context = {
            "layer": "database",
            "function": "get_transactions",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id

                filter_group = [
                    Transaction.user_id == self.user_id,
                ]

                if db_request.filters:
                    filters = self.format_filters(db_request.filters)
                    filter_group.extend(filters)

                query = self.db_session.query(
                    Transaction.transaction_id,
                    Transaction.transaction_type,
                    Transaction.transaction_info,
                    Transaction.transaction_amount,
                    Transaction.transaction_date,
                    Transaction.budget_id,
                    Budget.budget_name
                ).outerjoin(
                    Budget,
                    and_(
                        Transaction.budget_id == Budget.budget_id,
                        Transaction.user_id == Budget.user_id
                    )
                ).filter(
                    *filter_group
                ).order_by(
                    Transaction.transaction_date.desc()
                )

                if db_request.limit:
                    query = query.limit(db_request.limit)

                if db_request.offset:
                    query = query.offset(db_request.offset)

                results = query.all()

                if not results:
                    response = GetTransactionDBResponse(
                        transactions=[]
                    )

                    logger.debug("Response", {**log_context, "response": response})
                    return response

                response = GetTransactionDBResponse(
                    transactions=[
                        TransactionDetail(
                            transaction_id=transaction_id,
                            budget_id=budget_id,
                            budget_name=budget_name,
                            transaction_type=transaction_type,
                            transaction_info=transaction_info,
                            transaction_amount=transaction_amount,
                            transaction_date=transaction_date
                        )
                        for (
                            transaction_id,
                            transaction_type,
                            transaction_info,
                            transaction_amount,
                            transaction_date,
                            budget_id,
                            budget_name
                        ) in results
                    ]
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error fetching transactions: {e}")
            raise e

    def create_transaction(self, db_request: CreateTransactionDBRequest) -> CreateTransactionResponse:
        log_context = {
            "layer": "database",
            "function": "create_transaction",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                user_id = db_request.user_id
                transaction_id = db_request.transaction_id
                budget_id = db_request.budget_id
                transaction_type = db_request.transaction_type
                transaction_info = db_request.transaction_info
                transaction_amount = db_request.transaction_amount
                transaction_date = db_request.transaction_date

                # A budget was already checked against the user; without one, check the user here
                if not budget_id:
                    user = self.db_session.query(
                        User.user_id
                    ).filter(
                        User.user_id == user_id
                    ).first()

                    if not user:
                        raise UserNotFoundException(detail="User not found.")

                new_transaction = Transaction(
                    user_id=user_id,
                    transaction_id=transaction_id,
                    budget_id=budget_id,
                    transaction_type=transaction_type,
                    transaction_info=transaction_info,
                    transaction_amount=transaction_amount,
                    transaction_date=transaction_date
                )

                self.db_session.add(new_transaction)
                self.db_session.commit()

                response = CreateTransactionResponse(
                    message="Transaction created successfully",
                    transaction_id=transaction_id
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except (TransactionNotFoundException, UserNotFoundException) as e:
            raise e
        except Exception as e:
            logger.error(f"Error creating transaction: {e}")
            raise e

    def get_dashboard_totals(self, db_request: GetDashboardTotalsDBRequest) -> GetDashboardTotalsDBResponse:
        log_context = {
            "layer": "database",
            "function": "get_dashboard_totals",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id

                filter_group = [
                    Transaction.user_id == self.user_id,
                    Transaction.transaction_date >= db_request.from_date,
                    Transaction.transaction_date <= db_request.to_date
                ]

                results = self.db_session.query(
                    Transaction.transaction_type,
                    func.sum(Transaction.transaction_amount)
                ).filter(
                    *filter_group
                ).group_by(
                    Transaction.transaction_type
                ).all()

                totals = {
                    transaction_type: total_amount
                    for (
                        transaction_type,
                        total_amount
                    ) in results
                }

                response = GetDashboardTotalsDBResponse(
                    total_spent=totals.get(TransactionType.EXPENSE.value, 0),
                    total_earned=totals.get(TransactionType.INCOME.value, 0)
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error in get_dashboard_totals: {e}")
            raise e

    def get_dashboard_transactions(self, db_request: GetDashboardTransactionsDBRequest) -> GetDashboardTransactionsDBResponse:
        log_context = {
            "layer": "database",
            "function": "get_dashboard_transactions",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id

                filter_group = [
                    Transaction.user_id == self.user_id,
                ]

                if db_request.filters:
                    filters = self.format_filters(db_request.filters)
                    filter_group.extend(filters)

                order_group = [
                    Transaction.transaction_date.desc(),
                    Transaction.transaction_id
                ]

                if db_request.sort == DashboardTransactionSort.HIGHEST.value:
                    order_group.insert(0, Transaction.transaction_amount.desc())

                results = self.db_session.query(
                    Transaction.transaction_id,
                    Transaction.transaction_type,
                    Transaction.transaction_info,
                    Transaction.transaction_amount,
                    Transaction.transaction_date,
                    Transaction.budget_id,
                    Budget.budget_name
                ).outerjoin(
                    Budget,
                    and_(
                        Transaction.budget_id == Budget.budget_id,
                        Transaction.user_id == Budget.user_id
                    )
                ).filter(
                    *filter_group
                ).order_by(
                    *order_group
                ).limit(
                    db_request.limit
                ).all()

                response = GetDashboardTransactionsDBResponse(
                    transactions=[
                        TransactionDetail(
                            transaction_id=transaction_id,
                            budget_id=budget_id,
                            budget_name=budget_name,
                            transaction_type=transaction_type,
                            transaction_info=transaction_info,
                            transaction_amount=transaction_amount,
                            transaction_date=transaction_date
                        )
                        for (
                            transaction_id,
                            transaction_type,
                            transaction_info,
                            transaction_amount,
                            transaction_date,
                            budget_id,
                            budget_name
                        ) in results
                    ]
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error in get_dashboard_transactions: {e}")
            raise e
