"""Business logic for expense reimbursement claims."""

import logging
from typing import Any, Protocol

from app.utils.expense_calc import calculate_reimbursement


logger = logging.getLogger(__name__)


class ReceiptOcrClient(Protocol):
    """Minimal interface used by the receipt OCR provider."""

    def extract(self, receipt_url: str) -> dict[str, Any]:
        """Extract receipt data from a hosted image."""


class ExpenseDatabase(Protocol):
    """Minimal interface for storing submitted claims."""

    def save_claim(self, claim: dict[str, Any], receipt_data: dict[str, Any]) -> str:
        """Store a claim and return its identifier."""


def process_expense_claim(
    claim: dict[str, Any],
    ocr_client: ReceiptOcrClient,
    database: ExpenseDatabase,
) -> dict[str, Any]:
    """Enrich, total, and save a reimbursement claim."""
    receipt_data: dict[str, Any] | None = None
    try:
        receipt_data = ocr_client.extract(claim["receipt_url"])
        total = calculate_reimbursement(claim["amounts"])
        claim_id = database.save_claim(claim, receipt_data)
        return {"claim_id": claim_id, "final_amount": total}
    except Exception as exc:
        logger.exception(
            "Expense claim failed for %s with receipt data %s: %s",
            claim["employee_email"],
            receipt_data,
            exc,
        )
        raise
