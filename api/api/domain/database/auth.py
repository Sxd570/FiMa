from copy import deepcopy
from shared.logger import Logger
from sqlalchemy import *
from domain.interfaces.auth_interface import AuthInterface
from domain.models.io_models.auth_io_models import *
from domain.exceptions import (
    UserAlreadyExistsException,
    UserNotFoundException
)
from domain.models.tables.user import User
from shared.Utility.db_base import MySQLDatabase

logger = Logger(__name__)

_mysql_db_session = MySQLDatabase()


class AuthDatabase(AuthInterface):
    def __init__(self):
        self.mysql_db = _mysql_db_session
        self.db_session = None

    def create_user(self, db_payload: SignupDBRequest) -> SignupResponse:
        log_context = {
            "layer": "database",
            "function": "create_user",
            "input": {"db_payload": db_payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_id = db_payload.user_id
            user_email = db_payload.user_email
            user_name = db_payload.user_name
            password = db_payload.password

            filter_group = [
                User.user_id == user_id,
                User.user_email == user_email
            ]

            with self.mysql_db.get_session() as self.db_session:

                # Check if user already exists
                existing_user = self.db_session.query(
                    User
                ).filter(
                    *filter_group
                ).first()

                if existing_user:
                    logger.warning(f"User with ID {user_id} or email {user_email} already exists.")
                    raise UserAlreadyExistsException(detail="User already exists")

                new_user = User(
                    user_id=user_id,
                    user_name=user_name,
                    user_email=user_email,
                    user_password=password
                )

                self.db_session.add(new_user)
                self.db_session.commit()

                response = SignupResponse(
                    user_id=user_id
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except UserAlreadyExistsException as e:
            raise e
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            raise e

    def login(self, db_payload: LoginDBRequest):
        log_context = {
            "layer": "database",
            "function": "login",
            "input": {"db_payload": db_payload},
        }
        logger.debug("Input received", log_context)

        try:
            user_email = db_payload.user_email

            filter_group = [
                User.user_email == user_email,
            ]

            with self.mysql_db.get_session() as self.db_session:

                user = self.db_session.query(
                    User
                ).filter(
                    *filter_group
                ).first()

                if not user:
                    logger.warning(f"Login failed for email: {user_email}")
                    raise UserNotFoundException(detail="User not found")

                response = LoginDBResponse(
                    user_id=user.user_id,
                    user_password=user.user_password
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except UserNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error during login: {str(e)}")
            raise e

    def update_password(self, db_payload: ForgotPasswordDBRequest) -> ForgotPasswordResponse:
        log_context = {
            "layer": "database",
            "function": "update_password",
            "input": {"user_email": db_payload.user_email},
        }
        logger.debug("Input received", log_context)

        try:
            user_email = db_payload.user_email
            password = db_payload.password

            filter_group = [
                User.user_email == user_email,
            ]

            with self.mysql_db.get_session() as self.db_session:

                user = self.db_session.query(
                    User
                ).filter(
                    *filter_group
                ).first()

                if not user:
                    logger.warning(f"Password reset failed for email: {user_email}")
                    raise UserNotFoundException(detail="User not found")

                user.user_password = password
                self.db_session.commit()

                response = ForgotPasswordResponse(
                    user_id=user.user_id
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except UserNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error during password reset: {str(e)}")
            raise e