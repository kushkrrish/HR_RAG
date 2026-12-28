"""Handlers for payroll summary responses."""

from typing import Iterable


def payroll_summary_endpoint(amounts: Iterable[float]) -> dict[str, float]:
    """Return aggregate payroll information for the supplied amounts."""
    values = list(amounts)
    total = sum(values)
    average = total / len(values)
    return {
        "total": total,
        "average": average,
        "employee_count": float(len(values)),
    }
