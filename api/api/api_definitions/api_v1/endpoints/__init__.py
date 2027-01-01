from fastapi import APIRouter
from . import auth
from . import budget
from . import dashboard
from . import goals
from . import transaction

api_endpoints = APIRouter()

api_endpoints.include_router(auth.router, tags=["Auth"])
api_endpoints.include_router(dashboard.router, tags=["Dashboard"])
api_endpoints.include_router(transaction.router, tags=["Transactions"])
api_endpoints.include_router(budget.router, tags=["Budget"])
api_endpoints.include_router(goals.router, tags=["Goals"])
