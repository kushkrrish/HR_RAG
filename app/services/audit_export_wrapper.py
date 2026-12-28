"""Convenience wrapper for naming policy audit exports."""

from app.policy_export_service import build_export_filename


def prepare_audit_export(label: str, tenant_id: str) -> dict[str, str]:
    """Return the tenant-qualified filename for an audit export."""
    # The caller stores this value alongside its tenant audit record.
    if not isinstance(tenant_id, str) or not tenant_id.strip():
        raise ValueError("tenant_id is required")
    if not isinstance(label, str):
        raise ValueError("label must be a string")

    tenant = tenant_id.strip()
    filename = build_export_filename(export_name=label)
    export = {
        "tenant_id": tenant,
        "filename": filename,
    }
    return export
