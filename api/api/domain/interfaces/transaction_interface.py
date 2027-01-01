from abc import ABC, abstractmethod

from domain.models.io_models.transaction_io_models import (
    TransactionDetail,
    GetTransactionByIdDBRequest,
    UpdateTransactionDBRequest,
    UpdateTransactionResponse,
    DeleteTransactionDBRequest,
    DeleteTransactionResponse
)
from domain.models.io_models.dashboard_io_models import (
    GetDashboardTotalsDBRequest,
    GetDashboardTotalsDBResponse,
    GetDashboardTransactionsDBRequest,
    GetDashboardTransactionsDBResponse
)


class TransactionInterface(ABC):
    @abstractmethod
    def get_transactions(self, db_request):
        """
        Fetch transactions based on the provided request.
        
        :param db_request: An instance of GetTransactionDBRequest containing user ID and filters.
        :return: A list of transactions matching the request criteria.
        """
        pass

    @abstractmethod
    def create_transaction(self, db_request):
        """
        Create a new transaction based on the provided request.
        
        :param db_request: An instance of CreateTransactionDBRequest containing transaction details.
        :return: The created transaction details.
        """
        pass

    @abstractmethod
    def get_dashboard_totals(self, db_request: GetDashboardTotalsDBRequest) -> GetDashboardTotalsDBResponse:
        """
        Get the total spent and earned by a user between two dates.
        """
        pass

    @abstractmethod
    def get_dashboard_transactions(self, db_request: GetDashboardTransactionsDBRequest) -> GetDashboardTransactionsDBResponse:
        """
        Get a user's most recent or highest transactions.
        """
        pass

    @abstractmethod
    def get_transaction_by_id(self, db_request: GetTransactionByIdDBRequest) -> TransactionDetail:
        """
        Get one transaction of a user.
        """
        pass

    @abstractmethod
    def update_transaction(self, db_request: UpdateTransactionDBRequest) -> UpdateTransactionResponse:
        """
        Update a transaction and the spent totals of its budgets in one save.
        """
        pass

    @abstractmethod
    def delete_transaction(self, db_request: DeleteTransactionDBRequest) -> DeleteTransactionResponse:
        """
        Delete a transaction and take it off its budget's spent total in one save.
        """
        pass
