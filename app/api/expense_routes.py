"""Entry points for employee expense reimbursement claims."""

from typing import Any

from app.services.expense_service import ExpenseDatabase, ReceiptOcrClient, process_expense_claim


def submit_expense_claim(
    payload: dict[str, Any],
    ocr_client: ReceiptOcrClient,
    database: ExpenseDatabase,
) -> dict[str, Any]:
    """Submit an expense claim and return its reimbursement summary."""
    employee_id = payload["employee_id"]
    claim = {
        "employee_id": employee_id,
        "employee_email": payload["employee_email"],
        "receipt_url": payload["receipt_url"],
        "amounts": payload["amounts"],
    }
    result = process_expense_claim(claim, ocr_client, database)
    return {
        "employee_id": employee_id,
        "status": "submitted",
        "approved_amount": result["approved_amount"],
    }
