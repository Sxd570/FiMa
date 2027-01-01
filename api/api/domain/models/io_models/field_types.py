from datetime import date

# Text without control characters, for names
NAME_PATTERN = r"^[^\x00-\x1f\x7f-\x9f]*$"

# A month (2026-12)
MONTH_PATTERN = r"^[0-9]{4}-(0[1-9]|1[0-2])$"

# A month (2026-12) or a whole year (2026)
PERIOD_PATTERN = r"^[0-9]{4}(-(0[1-9]|1[0-2]))?$"

# A date (2026-12-31)
DATE_PATTERN = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"


def check_calendar_date(value: str) -> str:
    """Reject dates that have the right shape but do not exist, such as 2026-02-30."""
    date.fromisoformat(value)
    return value


def reject_boolean(value):
    """Stop true and false from being read as the amounts 1 and 0."""
    if isinstance(value, bool):
        raise ValueError("must be a number, not true or false")
    return value
