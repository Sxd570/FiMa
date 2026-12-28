from contextlib import asynccontextmanager
from uuid import uuid4
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from api_definitions.api_v1.api_router import api_router
from constants import APIConstants
from shared.logger import Logger
from shared.logger.correlation import CORRELATION_ID_HEADER, correlation_id
import logging

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = Logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

    print("[*] Server shutting down.")


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.middleware("http")
async def add_correlation_id(request: Request, call_next):
    request_id = request.headers.get(CORRELATION_ID_HEADER) or str(uuid4())
    # Not reset afterwards, so the global exception handler can still read it
    correlation_id.set(request_id)

    response = await call_next(request)
    response.headers[CORRELATION_ID_HEADER] = request_id
    return response


# Global Exception Handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    user_id = request.headers.get(APIConstants.KEY_USER_ID_HEADER.value)
    logger.error(f"User: {user_id} | Path: {request.url.path} | Unhandled Exception: {exc}")
    return JSONResponse(
        status_code=500,
        # The error text can hold SQL and its values, so it is logged and not returned
        content={"error_message": "Internal server error"},
        # Unhandled errors skip the middlewares' responses, so set their headers here
        headers={
            CORRELATION_ID_HEADER: correlation_id.get(),
            "Access-Control-Allow-Origin": request.headers.get("origin", "*"),
        },
    )

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    # The rejected input is left out: it can hold values that cannot be written as JSON
    errors = [
        {"type": error["type"], "loc": error["loc"], "msg": error["msg"]}
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={"detail": errors},
    )

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    user_id = request.headers.get(APIConstants.KEY_USER_ID_HEADER.value)
    logger.warning(f"User: {user_id} | Path: {request.url.path} | ValueError: {exc}")
    return JSONResponse(
        status_code=400,
        content={"error_message": f"{str(exc)}"},
    )
