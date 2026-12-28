from fastapi import HTTPException
from shared.logger import Logger
from shared.Utility.password_crypto import encrypt_password, verify_password
from shared.Utility.generate_id import (
    generate_user_id,
)
from domain.database.auth import AuthDatabase
from domain.models.io_models.auth_io_models import (
    LoginPayload,
    LoginDBRequest,
    LoginResponse,
    SignupPayload,
    SignupDBRequest,
    SignupResponse,
    ForgotPasswordPayload,
    ForgotPasswordDBRequest,
    ForgotPasswordResponse
)
from domain.exceptions import UserAlreadyExistsException, UserNotFoundException, InvalidCredentialsException

logger = Logger(__name__)


class AuthUseCase:
    def __init__(self):
        self.auth_database = AuthDatabase()

    def login(self, payload: LoginPayload) -> LoginResponse:
        log_context = {
            "layer": "use_case",
            "function": "login",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_email = payload.user_email
            input_password = payload.password

            # Prepare DB request without password (we only match on email/username)
            db_payload = LoginDBRequest(
                user_email=user_email
            )

            db_response = self.auth_database.login(
                db_payload=db_payload
            )

            stored_hashed_password = db_response.user_password

            if not verify_password(stored_hashed_password, input_password):
                raise InvalidCredentialsException(detail="Invalid credentials")

            del db_response.user_password

            login_response = LoginResponse(
                user_id=db_response.user_id
            )

            logger.debug("Response", {**log_context, "response": login_response})
            return login_response
        except (UserNotFoundException, InvalidCredentialsException) as e:
            logger.error(f"Login usecase failed: {str(e)}")
            raise e

    def signup(self, payload: SignupPayload) -> SignupResponse:
        log_context = {
            "layer": "use_case",
            "function": "signup",
            "input": {"payload": payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_name = payload.user_name
            user_email = payload.user_email
            password = payload.password

            user_id = generate_user_id(email=user_email)

            # Encrypt the password before saving to DB
            encrypted_password = encrypt_password(password)

            db_payload = SignupDBRequest(
                user_id=user_id,
                user_email=user_email,
                user_name=user_name,
                password=encrypted_password
            )

            db_response = self.auth_database.create_user(
                db_payload=db_payload
            )

            logger.debug("Response", {**log_context, "response": db_response})
            return db_response
        except UserAlreadyExistsException as e:
            raise e
        except Exception as e:
            logger.error(f"Signup usecase failed: {str(e)}")
            raise e

    def forgot_password(self, payload: ForgotPasswordPayload) -> ForgotPasswordResponse:
        log_context = {
            "layer": "use_case",
            "function": "forgot_password",
            # The new password is left out of the logs on purpose.
            "input": {"user_email": payload.user_email},
        }
        logger.debug("Input received", log_context)

        try:
            # Store only the hash, same as signup.
            encrypted_password = encrypt_password(payload.password)

            db_payload = ForgotPasswordDBRequest(
                user_email=payload.user_email,
                password=encrypted_password
            )

            db_response = self.auth_database.update_password(
                db_payload=db_payload
            )

            logger.debug("Response", {**log_context, "response": db_response})
            return db_response
        except UserNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Forgot password usecase failed: {str(e)}")
            raise e
