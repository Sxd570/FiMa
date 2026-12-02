from copy import deepcopy
from shared.logger import Logger
from sqlalchemy import *
from domain.interfaces.auth_interface import AuthInterface
from domain.models.io_models.auth_io_models import *
from domain.exceptions import UserAlreadyExistsException, UserNotFoundException
from domain.models.tables.user import User
from shared.Utility.db_base import MySQLDatabase

logger = Logger(__name__)

_mysql_db_session = MySQLDatabase()


class AuthDatabase(AuthInterface):
    def __init__(self):
        self.mysql_db = _mysql_db_session
        self.db_session = None

    def create_user(self, db_payload: SignupDBRequest) -> SignupResponse:
        try:
            user_id = db_payload.user_id
            user_email = db_payload.user_email
            user_name = db_payload.user_name
            password = db_payload.password

            filter_group = [
                User.user_id == user_id,
                User.user_email == user_email
            ]

            self.db_session = self.mysql_db.get_session()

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

            return SignupResponse(
                user_id=user_id
            )

        except UserAlreadyExistsException as e:
            raise e

        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            self.db_session.rollback()
            raise e
        
    def login(self, db_payload: LoginDBRequest):
        try:
            user_email = db_payload.user_email

            filter_group = [
                User.user_email == user_email,
            ]

            self.db_session = self.mysql_db.get_session()

            user = self.db_session.query(
                User
            ).filter(
                *filter_group
            ).first()

            if not user:
                logger.warning(f"Login failed for email: {user_email}")
                raise UserNotFoundException(detail="User not found")

            return LoginDBResponse(
                user_id=user.user_id,
                user_password=user.user_password
            )
        except UserNotFoundException as e:
            raise e

        except Exception as e:
            logger.error(f"Error during login: {str(e)}")
            raise e