from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, List
from domain.models.io_models.goals_io_models import GoalDetail
from domain.models.io_models.transaction_io_models import TransactionDetail


class DashboardTransactionSort(str, Enum):
    RECENT = "recent"
    HIGHEST = "highest"


class DashboardGoalSort(str, Enum):
    CLOSEST = "closest"
    SOONEST = "soonest"


class GetDashboardOverviewPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    period: str = Field(..., description="Month (YYYY-MM) or year (YYYY) to report on")


class GetDashboardTotalsDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    from_date: str = Field(..., description="First date to include (YYYY-MM-DD)")
    to_date: str = Field(..., description="Last date to include (YYYY-MM-DD)")


class GetDashboardTotalsDBResponse(BaseModel):
    total_spent: float = Field(0.0, description="Total of the expenses")
    total_earned: float = Field(0.0, description="Total of the income")


class GetDashboardOverviewResponse(BaseModel):
    period: str = Field(..., description="Month (YYYY-MM) or year (YYYY) reported on")
    previous_period: str = Field(..., description="The month or year before it")
    total_spent: float = Field(0.0, description="Total spent in the period")
    total_earned: float = Field(0.0, description="Total earned in the period")
    total_saved: float = Field(0.0, description="Earned minus spent; negative when more was spent")
    average_spent: float = Field(0.0, description="Average spent per day of a month, or per month of a year, so far")
    previous_total_spent: float = Field(
        0.0, description="Total spent in the previous period; only its same part while the period is still going"
    )
    previous_total_earned: float = Field(
        0.0, description="Total earned in the previous period; only its same part while the period is still going"
    )
    previous_average_spent: float = Field(0.0, description="Average spent per day or month in the whole previous period")


class GetDashboardSpendingPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    period: str = Field(..., description="Month (YYYY-MM) or year (YYYY) to report on")


class GetDashboardSpendingDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    from_date: str = Field(..., description="First date to include (YYYY-MM-DD)")
    to_date: str = Field(..., description="Last date to include (YYYY-MM-DD)")
    by_month: bool = Field(False, description="Group by month instead of by day")


class SpendingDetail(BaseModel):
    date: str = Field(..., description="Day (YYYY-MM-DD) or month (YYYY-MM) of the spending")
    budget_name: Optional[str] = Field(None, description="Name of the budget; empty for an expense without a budget")
    amount: float = Field(..., description="Amount spent on that budget on that date")


class GetDashboardSpendingDBResponse(BaseModel):
    spending: List[SpendingDetail] = Field([], description="Spending by date and budget")


class BudgetSpending(BaseModel):
    budget_name: Optional[str] = Field(None, description="Name of the budget; empty for expenses without a budget")
    amount: float = Field(..., description="Total spent on the budget in the period")


class GetDashboardSpendingResponse(BaseModel):
    period: str = Field(..., description="Month (YYYY-MM) or year (YYYY) reported on")
    previous_period: str = Field(..., description="The month or year before it")
    spending: List[SpendingDetail] = Field(
        [], description="Spending by date and budget: by day for a month, by month for a year; dates without spending are left out"
    )
    previous_spending: List[SpendingDetail] = Field([], description="The same for the previous period")
    budgets: List[BudgetSpending] = Field([], description="Total spent on each budget in the period, largest first")


class GetDashboardTransactionsPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    period: str = Field(..., description="Month (YYYY-MM) or year (YYYY) to report on")
    sort: str = Field(..., description="'recent' or 'highest'")
    limit: int = Field(..., ge=1, description="Number of transactions to return")


class GetDashboardTransactionsDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    filters: Optional[dict] = Field(None, description="Filters to apply to the transaction query")
    sort: str = Field(..., description="'recent' or 'highest'")
    limit: int = Field(..., ge=1, description="Number of transactions to return")


class GetDashboardTransactionsDBResponse(BaseModel):
    transactions: List[TransactionDetail] = Field([], description="List of transactions")


class GetDashboardTransactionsResponse(BaseModel):
    transactions: List[TransactionDetail] = Field([], description="List of transactions")


class GetDashboardGoalsPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    sort: str = Field(..., description="'closest' or 'soonest'")
    limit: int = Field(..., ge=1, description="Number of goals to return")


class GetDashboardGoalsDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    sort: str = Field(..., description="'closest' or 'soonest'")
    limit: int = Field(..., ge=1, description="Number of goals to return")


class GetDashboardGoalsDBResponse(BaseModel):
    goals: List[GoalDetail] = Field([], description="Goals that are not reached yet")


class GetDashboardGoalsResponse(BaseModel):
    goals: List[GoalDetail] = Field([], description="Goals that are not reached yet")
