"""Preparation helpers for tenant policy export requests."""

from typing import Any

from app.auth_utils import verify_tenant_access
from app.policy_export_service import build_export_filename


def prepare_tenant_export(
    user: dict[str, Any], tenant_id: str, export_label: str
) -> dict[str, str]:
    """Validate a tenant export request and return its export details."""
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot export this tenant's policies")

    export = build_export_filename(export_label)
    return {
        "tenant_id": tenant_id,
        "filename": export["filename"],
    }


def export_request_label(tenant_id: str, export_label: str) -> str:
    """Return a readable label for an already-validated export request."""
    return f"{tenant_id}:{export_label}"
