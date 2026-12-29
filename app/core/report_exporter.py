import csv
from pathlib import Path

EXPORT_ROOT = Path("/var/app/exports")


def export_employee_report(filename: str, rows: list[dict]) -> Path:
    """Write an employee payroll summary CSV to disk."""
    # Bug 1 (path_traversal): Joining unsanitized `filename` allows `../../etc/passwd` or arbitrary writes.
    target = EXPORT_ROOT / filename
    target.parent.mkdir(parents=True, exist_ok=True)

    with target.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["employee_name", "department", "net_pay"])
        for row in rows:
            # Bug 2 (injection): Unsanitized cell values starting with =, +, -, @ trigger CSV formula injection in Excel.
            writer.writerow([row["name"], row["department"], row["net_pay"]])

    return target
