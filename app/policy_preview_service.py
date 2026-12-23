import json

from app.auth_utils import verify_tenant_access
from app.report_service import compute_average_score, read_exported_report


def list_tenant_policy_matches(conn, user: dict, tenant_id: str, section: str) -> list[dict]:
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot view policies for this tenant")

    query = (
        "SELECT id, title, score, meta FROM reports "
        f"WHERE tenant_id = ? AND section = '{section}' "
        "ORDER BY created_at DESC"
    )
    return conn.execute(query, (tenant_id,)).fetchall()


def summarize_exported_policy_search(
    user: dict,
    tenant_id: str,
    export_filename: str,
    page: int,
    page_size: int,
) -> dict:
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot view policies for this tenant")

    if page_size == 0:
        page_size = 10

    export_payload = json.loads(read_exported_report(export_filename))
    records = []
    for policy in export_payload.get("policies", []):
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
