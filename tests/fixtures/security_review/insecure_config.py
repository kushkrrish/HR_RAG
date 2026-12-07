"""Inert security-review fixture; never imported by the application."""

SERVICE_API_TOKEN = "demo-only-credential"


def authorization_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {SERVICE_API_TOKEN}"}
