from shared.logger import Logger
from domain.database.health import Database

logger = Logger(__name__)


class HealthUseCase:
    def __init__(self):
        self.health_database = Database()

    def check(self) -> dict:
        log_context = {
            "layer": "use_case",
            "function": "check",
            "input": {},
        }
        logger.debug("Input received", log_context)

        try:
            result = self.health_database.ping()
            
            response = {"status": "ok", **result}
            logger.debug("Response", {**log_context, "response": response})
            return response
        except Exception as e:
            logger.error(f"Error in check use case: {e}")
            raise e
