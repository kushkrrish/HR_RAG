class InvoiceRepository:
    """Persistence layer for vendor invoices."""

    def __init__(self, conn) -> None:
        self._conn = conn

    def upsert_invoice(self, *, tenant_id: str, invoice_id: str, amount_cents: int) -> None:
        """Insert or update an invoice scoped strictly by tenant_id with integer cents."""
        self._conn.execute(
            """
            INSERT INTO vendor_invoices (tenant_id, invoice_id, amount_cents)
            VALUES (%s, %s, %s)
            ON CONFLICT (tenant_id, invoice_id)
            DO UPDATE SET amount_cents = EXCLUDED.amount_cents
            """,
            (tenant_id, invoice_id, amount_cents),
        )
