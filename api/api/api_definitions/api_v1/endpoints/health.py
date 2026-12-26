from fastapi import APIRouter
from fastapi.responses import JSONResponse
from domain.use_cases.health import HealthUseCase
from shared.logger import Logger

logger = Logger(__name__)

router = APIRouter()


@router.get("/health", tags=["health"])
def health_check():
    log_context = {
        "layer": "router",
        "function": "health_check",
        "input": {},
    }
    logger.info("Input received", log_context)

    try:
        use_case = HealthUseCase()
        result = use_case.check()
        response = JSONResponse(status_code=200, content=result)
        logger.debug("Response", {**log_context, "response": result})
        return response
    except Exception as e:
        response = JSONResponse(
            status_code=503,
            content={"status": "error", "database": "unreachable", "detail": str(e)},
        )
        logger.debug("Response", {**log_context, "response": response.body.decode()})
        return response
