from uuid import UUID
from fastapi import APIRouter, Body, Path
from shared.logger import Logger

from domain.use_cases.report import ReportUseCase
from domain.models.io_models.report_io_models import (
    GetReportChartPayload,
    GetReportChartRequest,
    GetReportCategoryRequest,
    GetReportCategoryPayload,
    GetReportChartResponse,
    GetReportCategoryResponse
)
from domain.exceptions import InvalidTimePeriodException

logger = Logger(__name__)
router = APIRouter()


@router.post("/report/{user_id}/transaction/chart", response_model=GetReportChartResponse)
async def get_report_transaction_chart(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"]),
    request: GetReportChartRequest = Body(...)
):
    log_context = {
        "layer": "router",
        "function": "get_report_transaction_chart",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        time_period = request.time_period
        transaction_type = request.transaction_type

        payload = GetReportChartPayload(
            user_id=str(user_id),
            time_period=time_period,
            transaction_type=transaction_type
        )
        report_use_case = ReportUseCase()

        response = report_use_case.get_report_chart(
            payload=payload
        )
        logger.debug("Response", {**log_context, "response": response})
        return response
    except InvalidTimePeriodException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in get_report_chart: {e}")
        raise e
    

@router.post("/report/{user_id}/category/chart", response_model=GetReportCategoryResponse)
async def get_report_category_chart(
    user_id: UUID = Path(..., description="ID of the user, as returned by signup or login", examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"]),
    request: GetReportCategoryRequest = Body(...)
):
    log_context = {
        "layer": "router",
        "function": "get_report_category_chart",
        "input": {"user_id": user_id, "request": request},
    }
    logger.info("Input received", log_context)

    try:
        time_period = request.time_period

        payload = GetReportCategoryPayload(
            user_id=str(user_id),
            time_period=time_period
        )

        report_use_case = ReportUseCase()
        response = report_use_case.get_report_category(
            payload=payload
        )
        logger.debug("Response", {**log_context, "response": response})
        return response
    except InvalidTimePeriodException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in get_report_category_chart: {e}")
        raise e