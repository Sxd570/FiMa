from fastapi import APIRouter, Query, Depends
from api_definitions.dependencies import get_user_id
from domain.models.io_models.field_types import PERIOD_PATTERN
from shared.logger import Logger
from domain.use_cases.budget import BudgetUseCase
from domain.use_cases.goals import GoalsUseCase
from domain.use_cases.transaction import TransactionUseCase
from domain.models.io_models.dashboard_io_models import (
    DashboardTransactionSort,
    DashboardGoalSort,
    GetDashboardOverviewPayload,
    GetDashboardOverviewResponse,
    GetDashboardSpendingPayload,
    GetDashboardSpendingResponse,
    GetDashboardTransactionsPayload,
    GetDashboardTransactionsResponse,
    GetDashboardGoalsPayload,
    GetDashboardGoalsResponse
)

logger = Logger(__name__)
router = APIRouter()


@router.get(
    "/dashboard/overview",
    response_model=GetDashboardOverviewResponse,
    description="Get the spent, earned, saved and average amounts of a period, compared with the one before."
)
async def get_dashboard_overview(
    user_id: str = Depends(get_user_id),
    period: str = Query(..., pattern=PERIOD_PATTERN, description="Month (YYYY-MM) or year (YYYY) to report on", examples=["2026-12"])
) -> GetDashboardOverviewResponse:
    log_context = {
        "layer": "router",
        "function": "get_dashboard_overview",
        "input": {"user_id": user_id, "period": period},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetDashboardOverviewPayload(
            user_id=user_id,
            period=period
        )

        transaction = TransactionUseCase()

        dashboard_overview = transaction.get_dashboard_overview(payload=payload)

        logger.debug("Response", {**log_context, "response": dashboard_overview})
        return dashboard_overview
    except Exception as e:
        logger.error(f"Error in get_dashboard_overview: {e}")
        raise e


@router.get(
    "/dashboard/spending",
    response_model=GetDashboardSpendingResponse,
    description="Get the spending of a period by day or month and by budget, with the period before."
)
async def get_dashboard_spending(
    user_id: str = Depends(get_user_id),
    period: str = Query(..., pattern=PERIOD_PATTERN, description="Month (YYYY-MM) or year (YYYY) to report on", examples=["2026-12"])
) -> GetDashboardSpendingResponse:
    log_context = {
        "layer": "router",
        "function": "get_dashboard_spending",
        "input": {"user_id": user_id, "period": period},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetDashboardSpendingPayload(
            user_id=user_id,
            period=period
        )

        budget = BudgetUseCase()

        dashboard_spending = budget.get_dashboard_spending(payload=payload)

        logger.debug("Response", {**log_context, "response": dashboard_spending})
        return dashboard_spending
    except Exception as e:
        logger.error(f"Error in get_dashboard_spending: {e}")
        raise e


@router.get(
    "/dashboard/transactions",
    response_model=GetDashboardTransactionsResponse,
    description="List the most recent or highest transactions of a period."
)
async def get_dashboard_transactions(
    user_id: str = Depends(get_user_id),
    period: str = Query(..., pattern=PERIOD_PATTERN, description="Month (YYYY-MM) or year (YYYY) to report on", examples=["2026-12"]),
    sort: DashboardTransactionSort = Query(DashboardTransactionSort.RECENT, description="Transactions to show: 'recent' or 'highest' (largest expenses), default 'recent'", examples=["recent"]),
    limit: int = Query(5, ge=1, le=100, description="Number of transactions to return, default 5", examples=[5])
) -> GetDashboardTransactionsResponse:
    log_context = {
        "layer": "router",
        "function": "get_dashboard_transactions",
        "input": {"user_id": user_id, "period": period, "sort": sort, "limit": limit},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetDashboardTransactionsPayload(
            user_id=user_id,
            period=period,
            sort=sort.value,
            limit=limit
        )

        transaction = TransactionUseCase()

        dashboard_transactions = transaction.get_dashboard_transactions(payload=payload)

        logger.debug("Response", {**log_context, "response": dashboard_transactions})
        return dashboard_transactions
    except Exception as e:
        logger.error(f"Error in get_dashboard_transactions: {e}")
        raise e


@router.get(
    "/dashboard/goals",
    response_model=GetDashboardGoalsResponse,
    description="List the unfinished goals closest to done or due soonest."
)
async def get_dashboard_goals(
    user_id: str = Depends(get_user_id),
    sort: DashboardGoalSort = Query(DashboardGoalSort.CLOSEST, description="Goals to show: 'closest' (to done) or 'soonest' (due), default 'closest'", examples=["closest"]),
    limit: int = Query(3, ge=1, le=100, description="Number of goals to return, default 3", examples=[3])
) -> GetDashboardGoalsResponse:
    log_context = {
        "layer": "router",
        "function": "get_dashboard_goals",
        "input": {"user_id": user_id, "sort": sort, "limit": limit},
    }
    logger.info("Input received", log_context)

    try:
        payload = GetDashboardGoalsPayload(
            user_id=user_id,
            sort=sort.value,
            limit=limit
        )

        goals = GoalsUseCase()

        dashboard_goals = goals.get_dashboard_goals(payload=payload)

        logger.debug("Response", {**log_context, "response": dashboard_goals})
        return dashboard_goals
    except Exception as e:
        logger.error(f"Error in get_dashboard_goals: {e}")
        raise e
