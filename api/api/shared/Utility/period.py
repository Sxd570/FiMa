from calendar import monthrange
from datetime import datetime


def is_year(period: str) -> bool:
    """
    Tell a year ('2026') from a month ('2026-12').
    """
    return len(period) == 4


def get_previous_period(period: str) -> str:
    """
    Get the month before a month, or the year before a year.

    Args:
        period (str): A month as 'YYYY-MM' or a year as 'YYYY'.

    Returns:
        str: The previous period, in the same format.
    """
    year = int(period[:4])
    if is_year(period):
        return f"{year - 1:04d}"

    month = int(period[5:])
    if month == 1:
        return f"{year - 1:04d}-12"
    return f"{year:04d}-{month - 1:02d}"


def get_period_range(period: str) -> tuple[str, str]:
    """
    Get the first and last date of a period, for comparing with 'YYYY-MM-DD' text.

    The last day is always 31: dates are compared as text, so it also covers shorter months.

    Args:
        period (str): A month as 'YYYY-MM' or a year as 'YYYY'.

    Returns:
        tuple[str, str]: The first and last date.
    """
    if is_year(period):
        return f"{period}-01-01", f"{period}-12-31"
    return f"{period}-01", f"{period}-31"


def get_period_length(period: str) -> int:
    """
    Get the number of days in a month, or of months in a year.

    Args:
        period (str): A month as 'YYYY-MM' or a year as 'YYYY'.

    Returns:
        int: The number of days or months.
    """
    if is_year(period):
        return 12
    return monthrange(int(period[:4]), int(period[5:]))[1]


def get_period_progress(period: str, now: datetime) -> tuple[int, str]:
    """
    Get how much of a period has begun, and the part of the previous period to compare it with.

    A period that is still going is compared with the same part of the previous one:
    on 2027-01-15, January 2027 is compared with December up to 2026-12-15.

    Args:
        period (str): A month as 'YYYY-MM' or a year as 'YYYY'.
        now (datetime): The current date.

    Returns:
        tuple[int, str]: The days of the month (or months of the year) that have begun,
            and the last date of the previous period to include.
    """
    today = now.strftime("%Y-%m-%d")
    from_date, to_date = get_period_range(period)
    previous_period = get_previous_period(period)
    _, previous_to_date = get_period_range(previous_period)

    # Not started yet
    if today < from_date:
        return 0, previous_to_date

    # Already finished
    if today > to_date:
        return get_period_length(period), previous_to_date

    # Still going
    if is_year(period):
        return now.month, f"{previous_period}-{now.strftime('%m-%d')}"
    return now.day, f"{previous_period}-{now.strftime('%d')}"


def get_month_from_date(date: str) -> str:
    """
    Get the month of a date.

    Args:
        date (str): A date as 'YYYY-MM-DD'.

    Returns:
        str: The month as 'YYYY-MM'.
    """
    year, month, _ = date.split("-")
    return f"{year}-{month}"
