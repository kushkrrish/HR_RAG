import json
import re
from pathlib import PurePosixPath

from app.auth_utils import verify_tenant_access
from app.report_service import compute_average_score, read_exported_report


def list_tenant_policy_matches(conn, user: dict, tenant_id: str, section: str) -> list[dict]:
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot view policies for this tenant")
    if not isinstance(section, str) or not section.strip():
        raise ValueError("section is required")

    query = (
        "SELECT id, title, score, meta FROM reports "
        "WHERE tenant_id = ? AND section = ? "
        "ORDER BY created_at DESC"
    )
    return conn.execute(query, (tenant_id, section.strip())).fetchall()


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


def summarize_exported_policy_search(
    user: dict,
    tenant_id: str,
    export_filename: str,
    page: int,
    page_size: int,
) -> dict:
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot view policies for this tenant")
    _validate_export_filename(tenant_id, export_filename)

    try:
        export_payload = json.loads(read_exported_report(export_filename))
    except json.JSONDecodeError as exc:
        raise ValueError("exported policy search must contain valid JSON") from exc
    if not isinstance(export_payload, dict):
        raise ValueError("exported policy search must be an object")

    policies = export_payload.get("policies")
    if not isinstance(policies, list) or not policies:
        raise ValueError("exported policy search must contain policies")

    records = []
    for policy in policies:
        if not isinstance(policy, dict):
            raise ValueError("each exported policy must be an object")
        records.append(
            {
                "score": policy.get("score", 0),
                "meta": json.dumps(
                    {
                        "source": policy.get("source"),
                        "section": policy.get("section"),
                    }
                ),
            }
        )

    summary = compute_average_score(records, page, page_size)
    return {
        "query": export_payload.get("query"),
        "average_score": summary["average_score"],
        "metadata": summary["metadata"],
        "records": summary["records"],
    }
