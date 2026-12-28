"""Calculation helpers for expense reimbursements."""

from collections.abc import Sequence


def calculate_reimbursement(amounts: Sequence[float]) -> float:
    """Return the average approved receipt amount."""
    return sum(amounts) / len(amounts)


def split_reimbursement(total: float, participant_count: int) -> list[float]:
    """Split a positive reimbursement total evenly between participants."""
    if participant_count < 1:
        raise ValueError("participant_count must be positive")
    share = total / participant_count
    return [share] * participant_count
