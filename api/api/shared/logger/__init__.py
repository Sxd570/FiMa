import json
import logging
import os
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel

from shared.logger.correlation import CorrelationIdFilter

load_dotenv()

LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()


def _to_json(value):
    """Turn values json can't serialise (models, UUIDs, Decimals) into ones it can."""
    return value.model_dump() if isinstance(value, BaseModel) else str(value)


class Logger:
    def __init__(self, name: Optional[str] = None, level: str = LOG_LEVEL):
        self.logger = logging.getLogger(name if name else __name__)
        self.logger.setLevel(level)
        # The root logger has its own handler, so don't print every line twice
        self.logger.propagate = False
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('[%(asctime)s] %(levelname)s [cid=%(correlation_id)s] in %(name)s: %(message)s')
            handler.setFormatter(formatter)
            handler.addFilter(CorrelationIdFilter())
            self.logger.addHandler(handler)


    def _log(self, level: int, msg: str, log_context: Optional[dict], *args, **kwargs):
        # Skip serialising the context when the level is turned off
        if not self.logger.isEnabledFor(level):
            return
        if log_context is not None:
            context = json.dumps(log_context, default=_to_json)
            # Passed as an argument so a "%" in the input is not treated as a format string
            msg, args = "%s | %s", (msg, context)
        self.logger.log(level, msg, *args, **kwargs)


    def debug(self, msg: str, log_context: Optional[dict] = None, *args, **kwargs):
        self._log(logging.DEBUG, msg, log_context, *args, **kwargs)


    def info(self, msg: str, log_context: Optional[dict] = None, *args, **kwargs):
        self._log(logging.INFO, msg, log_context, *args, **kwargs)


    def warning(self, msg: str, log_context: Optional[dict] = None, *args, **kwargs):
        self._log(logging.WARNING, msg, log_context, *args, **kwargs)


    def error(self, msg: str, log_context: Optional[dict] = None, *args, **kwargs):
        self._log(logging.ERROR, msg, log_context, *args, **kwargs)
