from abc import ABC, abstractmethod


from domain.models.io_models.budget_io_models import (
    GetBudgetOverviewDBRequest,
    GetBudgetsDBRequest,
    GetBudgetsDBResponse,
    EditBudgetDetailDBRequest,
    DeleteBudgetDetailDBRequest,
    GetBudgetDBRequest,
    BudgetDetail
)
from domain.models.io_models.dashboard_io_models import (
    GetDashboardSpendingDBRequest,
    GetDashboardSpendingDBResponse
)

class BudgetInterface(ABC):
    @abstractmethod
    def get_total_budget(self, db_request: GetBudgetOverviewDBRequest) -> float:
        """
        Get the total budget for a user for a given month.
        """
        pass

    @abstractmethod
    def get_total_spent(self, db_request: GetBudgetOverviewDBRequest) -> float:
        """
        Get the total amount spent by a user for a given month.
        """
        pass

    @abstractmethod
    def get_near_limit_count(self, db_request: GetBudgetOverviewDBRequest) -> int:
        """
        Get the count of budgets near their limit for a user for a given month.
        """
        pass

    @abstractmethod
    def get_over_limit_count(self, db_request: GetBudgetOverviewDBRequest) -> int:
        """
        Get the count of budgets over their limit for a user for a given month.
        """
        pass

    @abstractmethod
    def get_budgets(self, db_request: GetBudgetsDBRequest) -> GetBudgetsDBResponse:
        """
        Get the ID and name of a user's budgets for a given month, one page at a time.
        """
        pass

    @abstractmethod
    def get_budget_by_id(self, db_request: GetBudgetDBRequest) -> BudgetDetail:
        """
        Get one budget of a user.
        """
        pass

    @abstractmethod
    def edit_budget_limit(self, db_request: EditBudgetDetailDBRequest) -> dict:
        """
        Edit the budget limit for a specific budget.
        """
        pass

    @abstractmethod
    def delete_budget(self, db_request: DeleteBudgetDetailDBRequest) -> dict:
        """
        Delete a specific budget for a user.
        """
        pass

    @abstractmethod
    def get_dashboard_spending(self, db_request: GetDashboardSpendingDBRequest) -> GetDashboardSpendingDBResponse:
        """
        Get the amount spent by a user between two dates, by day or month and by budget.
        """
        pass
