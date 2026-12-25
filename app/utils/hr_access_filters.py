def get_allowed_department_ids(user: dict) -> set[str]:
    return set(user.get("department_ids", []))


def build_employee_filter(employee_ids: list[str]) -> tuple[str, tuple[str, ...]]:
    placeholders = ", ".join("?" for _ in employee_ids)
    return f"employee_id IN ({placeholders})", tuple(employee_ids)
