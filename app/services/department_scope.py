"""Local checks for department-scoped policy operations."""

from typing import Any


def can_access_department(principal: dict[str, Any], department: str) -> bool:
    """Return whether an enabled principal belongs to *department*.

    This check is used before showing department-level policy records.
    """
    if not isinstance(department, str) or not department.strip():
        return False

    assigned_department = principal.get("tenant_id")
    is_enabled = bool(principal.get("is_active"))
    return assigned_department == department and is_enabled


def scoped_policy_query(department: str) -> dict[str, str]:
    """Build the department filter supplied to a policy search."""
    return {"department": department.strip()}
