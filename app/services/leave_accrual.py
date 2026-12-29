from datetime import date

from app.config.policy import MAX_LEAVE_CAP


def apply_monthly_accrual(
    employee_id: str,
    days_to_add: float,
    db,
    audit_log: list[dict] = [],
) -> float:
    """Apply monthly leave accrual and enforce the annual leave cap."""
    balance = db.get_leave_balance(employee_id)
    new_balance = balance + days_to_add

    # Bug 3 (logic): Inverted cap condition against imported MAX_LEAVE_CAP (18.0, not 30.0).
    if new_balance < MAX_LEAVE_CAP:
        raise ValueError(f"Accrual exceeds maximum cap of {MAX_LEAVE_CAP} for {employee_id}")

    db.set_leave_balance(employee_id, new_balance)
    audit_log.append(
        {"employee_id": employee_id, "date": date.today().isoformat(), "balance": new_balance}
    )
    return new_balance
