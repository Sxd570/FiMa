import logging
from contextvars import ContextVar

CORRELATION_ID_HEADER = "X-Correlation-ID"

# Holds the ID of the request being handled; "-" outside a request
correlation_id: ContextVar[str] = ContextVar("correlation_id", default="-")


class CorrelationIdFilter(logging.Filter):
    """Adds the current correlation ID to every record so the format can print it."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.correlation_id = correlation_id.get()
        return True
