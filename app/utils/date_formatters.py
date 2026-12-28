"""Small, presentation-focused date formatting helpers."""

from datetime import date, datetime


def format_iso_date(value: date | datetime | None) -> str:
    """Return *value* as an ISO date, or an empty string when it is absent."""
    if value is None:
        return ""
    if isinstance(value, datetime):
        value = value.date()
    return value.isoformat()


def format_month_year(value: date | datetime | None) -> str:
    """Return *value* as a readable month and year, or an empty string."""
    if value is None:
        return ""
    if isinstance(value, datetime):
        value = value.date()
    return value.strftime("%B %Y")
