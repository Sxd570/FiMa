from shared.logger import Logger
from sqlalchemy import text
from shared.Utility.db_base import MySQLDatabase

logger = Logger(__name__)


_mysql_db_session = MySQLDatabase()


class Database:
    def __init__(self):
        self.mysql_db = _mysql_db_session
        self.db_session = None

    def ping(self) -> dict:
        log_context = {
            "layer": "database",
            "function": "ping",
            "input": {},
        }
        logger.debug("Input received", log_context)

        try:
            self.db_session = self.mysql_db.get_session()
            self.db_session.execute(text("SELECT 1"))
            response = {"database": "connected"}
            logger.debug("Response", {**log_context, "response": response})
            return response
        except Exception as e:
            logger.error(f"Error in ping: {e}")
            raise e
