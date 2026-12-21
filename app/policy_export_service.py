import json
import re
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
    end = (page + 1) * page_size
    matches = retriever.search(query, limit=end)
    page_matches = matches[page * page_size : end]

    policies = []
    for match in page_matches:
        metadata = match.get("metadata", {})
        if isinstance(metadata, str):
            metadata = json.loads(metadata)
        policies.append(
            {
                "content": match["content"],
                "source": metadata.get("source"),
                "section": metadata.get("section"),
                "score": match.get("score", 0),
            }
        )

    average_score = sum(policy["score"] for policy in policies) / len(policies)
    payload = {
        "query": query,
        "tenant_id": tenant_id,
        "page": page,
        "page_size": page_size,
        "average_score": average_score,
        "policies": policies,
    }

    export_path = Path(get_export_dir()) / tenant_id / filename
    export_path.parent.mkdir(parents=True, exist_ok=True)
    export_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    return {
        "filename": filename,
        "download_path": str(export_path),
        "result_count": len(policies),
        "has_more": len(matches) > end,
    }
