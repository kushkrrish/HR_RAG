"""Safe helpers for generating simple URL slugs."""

import re


def normalize_slug(value: str | None) -> str:
    """Convert text to a lowercase, hyphen-separated slug.

    Missing or whitespace-only input produces an empty string.
    """
    if not value or not value.strip():
        return ""
    normalized = value.strip().casefold()
    normalized = re.sub(r"[^a-z0-9]+", "-", normalized)
    return normalized.strip("-")
