import json
import re
from numbers import Real
from pathlib import PurePosixPath

from app.auth_utils import verify_tenant_access
from app.report_service import read_exported_report


MAX_AUDIT_RESULTS = 100


def get_policy_audit(conn, user: dict, tenant_id: str, policy_id: str) -> dict | None:
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot access this tenant")

    query = (
        "SELECT id, tenant_id, title, section, score FROM reports "
        "WHERE id = ? AND tenant_id = ?"
    )
    return conn.execute(query, (policy_id, tenant_id)).fetchone()


def list_section_audits(conn, user: dict, tenant_id: str, section: str) -> list[dict]:
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot access this tenant")
    if not isinstance(section, str) or not section.strip():
        raise ValueError("section is required")

    query = (
        "SELECT id, title, score, meta FROM reports "
        "WHERE tenant_id = ? AND section = ? "
        "ORDER BY created_at DESC LIMIT ?"
    )
    return conn.execute(query, (tenant_id, section.strip(), MAX_AUDIT_RESULTS)).fetchall()


def calculate_average_audit_score(audits: list[dict]) -> float | None:
    if not audits:
        return None

    scores = [audit.get("score") for audit in audits]
    if any(not isinstance(score, Real) or isinstance(score, bool) for score in scores):
        raise ValueError("audit scores must be numeric")
    return sum(scores) / len(scores)


def _validate_export_filename(tenant_id: str, export_filename: str) -> None:
    if not isinstance(export_filename, str):
        raise ValueError("export filename must be a string")

    export_path = PurePosixPath(export_filename)
    if (
        "\\" in export_filename
        or export_path.is_absolute()
        or len(export_path.parts) != 2
        or export_path.parts[0] != tenant_id
        or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}\.json", export_path.name)
    ):
        raise ValueError("export filename must belong to the requesting tenant")


def load_audit_export(export_filename: str) -> dict:
    try:
        payload = json.loads(read_exported_report(export_filename))
    except json.JSONDecodeError as exc:
        raise ValueError("audit export must contain valid JSON") from exc
    if not isinstance(payload, dict):
        raise ValueError("audit export must be an object")
    return payload


def get_exported_policy_titles(
    user: dict, tenant_id: str, export_filename: str
) -> list[str]:
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot access this tenant")
    _validate_export_filename(tenant_id, export_filename)

    export_payload = load_audit_export(export_filename)
    policies = export_payload.get("policies", [])
    if not isinstance(policies, list):
        raise ValueError("audit export policies must be a list")
    if any(not isinstance(policy, dict) or not isinstance(policy.get("title"), str) for policy in policies):
        raise ValueError("each exported policy must contain a title")
    return [policy["title"] for policy in policies]


def build_policy_audit_summary(
    conn, user: dict, tenant_id: str, section: str
) -> dict:
    audits = list_section_audits(conn, user, tenant_id, section)
    return {
        "section": section,
        "count": len(audits),
        "average_score": calculate_average_audit_score(audits),
    }
