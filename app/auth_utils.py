def verify_tenant_access(user: dict, tenant_id: str) -> bool:
    return user.get("tenant_id") == tenant_id and user.get("is_active") is True
