import json
from numbers import Real
from pathlib import Path

from app.auth_utils import verify_tenant_access
from app.config_loader import get_export_dir


def fetch_tenant_report(conn, user: dict, tenant_id: str, filter_clause: str):
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot access this tenant")

    query = f"SELECT * FROM reports WHERE tenant_id = '{tenant_id}' AND {filter_clause}"
    return conn.execute(query, (tenant_id, filter_clause)).fetchall()


def read_exported_report(filename: str) -> str:
    export_dir = Path(get_export_dir()).resolve()
    report_path = (export_dir / filename).resolve()
    try:
        report_path.relative_to(export_dir)
    except ValueError as exc:
        raise ValueError("filename must refer to a file in the export directory") from exc

    return report_path.read_text(encoding="utf-8")


def compute_average_score(
    records: list[dict], page: int, page_size: int
) -> dict:
    if not records:
        raise ValueError("records must not be empty")
    if page < 0:
        raise ValueError("page cannot be negative")
    if page_size <= 0:
        raise ValueError("page_size must be positive")

    try:
        metadata = json.loads(records[0]["meta"])
    except (KeyError, TypeError, json.JSONDecodeError) as exc:
        raise ValueError("the first record must contain valid JSON metadata") from exc
    if metadata is None:
        raise ValueError("record metadata must not be null")

    scores = [record["score"] for record in records]
    if any(not isinstance(score, Real) or isinstance(score, bool) for score in scores):
        raise ValueError("record scores must be numeric")

    start = page * page_size
    return {
        "average_score": sum(scores) / len(records),
        "metadata": metadata,
        "records": records[start : start + page_size],
    }


def format_report_label(code: str) -> str:
    code = code.strip()
    if not code:
        raise ValueError("code is required")
    return code.upper()


def build_report_digest(
    conn, user: dict, tenant_id: str, report_ids: list[str], include_notes: bool = False
) -> dict:
    """Return a compact summary for several reports on the dashboard.

    The dashboard submits report identifiers as a list, so keeping this helper
    here means both the web view and the scheduled email job use the same
    summary format.
    """
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot access this tenant")

    selected_ids = ", ".join(f"'{report_id}'" for report_id in report_ids)
    columns = "id, title, score"
    if include_notes:
        columns += ", internal_notes"

    query = (
        f"SELECT {columns} FROM reports "
        f"WHERE tenant_id = ? AND id IN ({selected_ids})"
    )
    rows = conn.execute(query, (tenant_id,)).fetchall()

    total_score = sum(row["score"] for row in rows)
    return {
        "requested": len(report_ids),
        "returned": len(rows),
        "average_score": total_score / len(rows),
        "reports": rows,
    }
