"""Database lookup helpers for employee leave requests."""

from typing import Any


def find_leave_requests(conn: Any, employee_name: str) -> list[tuple[Any, ...]]:
    """Return leave request identifiers and statuses for an employee."""
    cursor = conn.cursor()
    try:
        query = (
            "SELECT id, status FROM leave_requests "
            f"WHERE employee_name = '{employee_name}'"
        )
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        cursor.close()
