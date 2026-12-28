from fastapi import APIRouter
from shared.logger import Logger
from domain.use_cases.auth import AuthUseCase
from domain.models.io_models.auth_io_models import (
    LoginRequest,
    LoginPayload,
    SignupRequest,
    SignupPayload,
    LoginResponse,
    SignupResponse,
    ForgotPasswordRequest,
    ForgotPasswordPayload,
    ForgotPasswordResponse
)
from domain.exceptions import UserAlreadyExistsException, UserNotFoundException, InvalidCredentialsException


logger = Logger(__name__)

router = APIRouter()


@router.post(
    "/login",
    response_model=LoginResponse,
    description="Log in to an account."
)
async def login(request: LoginRequest) -> LoginResponse:
    log_context = {
        "layer": "router",
        "function": "login",
        "input": {"request": request},
    }
    logger.info("Input received", log_context)

    try:
        user_email = request.user_email
        password = request.password

        payload = LoginPayload(
            user_email=user_email,
            password=password
        )

        auth = AuthUseCase()

        response = auth.login(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": response})
        return response
    except (UserNotFoundException, InvalidCredentialsException) as e:
        raise e
    except Exception as e:
        logger.error(f"Login failed: {str(e)}")
        raise e


@router.post(
    "/signup",
    response_model=SignupResponse,
    description="Create a new account."
)
async def signup(request: SignupRequest) -> SignupResponse:
    log_context = {
        "layer": "router",
        "function": "signup",
        "input": {"request": request},
    }
    logger.info("Input received", log_context)

    try:
        user_email = request.user_email
        password = request.password
        user_name = request.user_name

        payload = SignupPayload(
            user_email=user_email,
            password=password,
            user_name=user_name
        )

        auth = AuthUseCase()

        response = auth.signup(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": response})
        return response
    except UserAlreadyExistsException as e:
        raise e
    except Exception as e:
        logger.error(f"Signup failed: {str(e)}")
        raise e


@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    description="Reset an account's password, identified by email. PoC: ownership of the email is not verified."
)
async def forgot_password(request: ForgotPasswordRequest) -> ForgotPasswordResponse:
    log_context = {
        "layer": "router",
        "function": "forgot_password",
        # The new password is left out of the logs on purpose.
        "input": {"user_email": request.user_email},
    }
    logger.info("Input received", log_context)

    try:
        payload = ForgotPasswordPayload(
            user_email=request.user_email,
            password=request.password
        )

        auth = AuthUseCase()

        response = auth.forgot_password(
            payload=payload
        )

        logger.debug("Response", {**log_context, "response": response})
        return response
    except UserNotFoundException as e:
        raise e
    except Exception as e:
        logger.error(f"Forgot password failed: {str(e)}")
        raise e