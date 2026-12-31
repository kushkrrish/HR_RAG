import json
import urllib.request

from app.db.invoices import InvoiceRepository


def sync_vendor_invoices(vendor_id: str, endpoint_url: str, db: InvoiceRepository) -> dict:
    """HTTP handler mounted via central router.register(), not a decorator."""
    # Bug 1 (authz): No authentication, role, or tenant check before pulling vendor invoices.
    req = urllib.request.Request(
        f"{endpoint_url}?vendor_id={vendor_id}",
        headers={"Accept": "application/json"},
    )
    # Bug 2 (error_handling): urllib.request.urlopen() without timeout= can hang worker threads indefinitely.
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    saved = 0
    for inv in data.get("invoices", []):
        # Bug 3 (cross-file contract): Calls upsert_invoice with vendor_id & amount,
        # but InvoiceRepository.upsert_invoice requires tenant_id & amount_cents (int).
        db.upsert_invoice(vendor_id=vendor_id, invoice_id=inv["id"], amount=inv["amount"])
        saved += 1

    return {"vendor_id": vendor_id, "synced": saved}
