import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from dotenv import load_dotenv
from shared.logger import Logger

logger = Logger(__name__)
Base = declarative_base()

load_dotenv()


class MySQLDatabase:
    def __init__(self):
        try:
            self.config = {
                "user": os.environ["DB_USER"],
                "password": os.environ["DB_PASSWORD"],
                "host": os.environ["DB_HOST"],
                "port": os.environ["DB_PORT"],
                "database": os.environ["DB_NAME"],
                "pool_size": int(os.environ["DB_POOL_SIZE"]),
                "max_overflow": int(os.environ["DB_MAX_OVERFLOW"]),
                "pool_timeout": int(os.environ["DB_POOL_TIMEOUT"]),
            }

            debug_params = {}
            if os.environ.get("LOG_LEVEL") == "DEBUG":
                debug_params["echo"] = True

            # Create engine
            self.engine = create_engine(
                f"mysql+pymysql://{self.config['user']}:{self.config['password']}@{self.config['host']}:{self.config['port']}/{self.config['database']}",
                pool_size=self.config["pool_size"],
                max_overflow=self.config["max_overflow"],
                pool_timeout=self.config["pool_timeout"],
                pool_pre_ping=True,
                **debug_params
            )

            self.Session = sessionmaker(bind=self.engine)
        except Exception as e:
            logger.error(f"Error initializing SQLDatabase: {e}")
            raise e

    def get_session(self):
        """
        Return a new DB session. Use it in a `with` block: closing the session
        rolls back anything that was not committed.
        """
        return self.Session()
