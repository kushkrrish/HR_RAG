import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

from app.auth_utils import verify_tenant_access
from app.config_loader import get_export_dir


def build_export_filename(label: str) -> str:
    if not isinstance(label, str):
        raise ValueError("export label must be a string")

    normalized = label.strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", normalized):
        raise ValueError("export label must contain only letters, numbers, hyphens, and underscores")

    return f"{normalized}.json"


def validate_pagination(page: int, page_size: int) -> tuple[int, int]:
    if isinstance(page, bool) or not isinstance(page, int) or page < 0:
        raise ValueError("page must be a non-negative integer")
    if isinstance(page_size, bool) or not isinstance(page_size, int) or not 1 <= page_size <= 100:
        raise ValueError("page_size must be an integer between 1 and 100")
    return page, page_size


def _tenant_directory(export_root: Path, tenant_id: str) -> Path:
    if not isinstance(tenant_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", tenant_id):
        raise ValueError("tenant_id contains unsupported characters")

    tenant_dir = (export_root / tenant_id).resolve()
    try:
        tenant_dir.relative_to(export_root)
    except ValueError as exc:
        raise ValueError("tenant export directory must stay within the export root") from exc
    return tenant_dir


def _parse_metadata(value: Any) -> dict:
    if value is None:
        return {}
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError as exc:
            raise ValueError("retrieval metadata must contain valid JSON") from exc
    if not isinstance(value, dict):
        raise ValueError("retrieval metadata must be an object")
    return value


def _write_json_atomically(destination: Path, payload: dict) -> None:
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destination.parent, delete=False
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(payload, temporary_file, indent=2)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
        temporary_path.replace(destination)
    except Exception:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise


def export_policy_search(
    retriever: Any,
    user: dict,
    tenant_id: str,
    query: str,
    page: int,
    page_size: int,
    export_label: str,
) -> dict:
    if not verify_tenant_access(user, tenant_id):
        raise PermissionError("User cannot export policies for this tenant")

    filename = build_export_filename(export_label)
    page, page_size = validate_pagination(page, page_size)
    start = page * page_size
    end = start + page_size
    matches = retriever.search(query, tenant_id=tenant_id, limit=end + 1)
    page_matches = matches[start:end]

    policies = []
    for match in page_matches:
        metadata = _parse_metadata(match.get("metadata"))
        policies.append(
            {
                "content": match["content"],
                "source": metadata.get("source"),
                "section": metadata.get("section"),
                "score": match.get("score", 0),
            }
        )

    average_score = (
        sum(policy["score"] for policy in policies) / len(policies) if policies else None
    )
    payload = {
        "query": query,
        "tenant_id": tenant_id,
        "page": page,
        "page_size": page_size,
        "average_score": average_score,
        "policies": policies,
    }

    export_root = Path(get_export_dir()).resolve()
    tenant_dir = _tenant_directory(export_root, tenant_id)
    tenant_dir.mkdir(parents=True, exist_ok=True)
    export_path = tenant_dir / filename
    _write_json_atomically(export_path, payload)

    return {
        "filename": filename,
        "download_key": f"{tenant_id}/{filename}",
        "result_count": len(policies),
        "has_more": len(matches) > end,
    }
