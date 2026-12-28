from datetime import date
from typing import Annotated
from pydantic import AfterValidator, BeforeValidator, StringConstraints
from constants import LimitConstants


def check_calendar_date(value: str) -> str:
    """Reject dates that have the right shape but do not exist, such as 2026-02-30."""
    date.fromisoformat(value)
    return value


def reject_boolean(value):
    """Stop true and false from being read as the amounts 1 and 0."""
    if isinstance(value, bool):
        raise ValueError("must be a number, not true or false")
    return value


# An amount of money: a whole number, so 450.0 is accepted but 450.5 is not
WholeAmount = Annotated[int, BeforeValidator(reject_boolean)]

# Required text such as a name: surrounding spaces are removed, it cannot be blank or hold control characters
NameText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=LimitConstants.KEY_MAX_TEXT_LENGTH.value, pattern=r"^[^\x00-\x1f\x7f-\x9f]*$")]

DescriptionText = Annotated[str, StringConstraints(max_length=LimitConstants.KEY_MAX_TEXT_LENGTH.value)]

# Also used by the query parameters, which need the pattern passed to Query() itself
MONTH_PATTERN = r"^[0-9]{4}-(0[1-9]|1[0-2])$"

MonthText = Annotated[str, StringConstraints(pattern=MONTH_PATTERN)]

DateText = Annotated[str, StringConstraints(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"), AfterValidator(check_calendar_date)]
