import json
import unittest
from unittest.mock import patch

from app.policy_audit_service import (
    MAX_AUDIT_RESULTS,
    build_policy_audit_summary,
    get_exported_policy_titles,
    get_policy_audit,
)


class FakeConnection:
    def __init__(self, rows=None, row=None):
        self.rows = rows or []
        self.row = row
        self.query = None
        self.parameters = None

    def execute(self, query, parameters):
        self.query = query
        self.parameters = parameters
        return self

    def fetchall(self):
        return self.rows

    def fetchone(self):
        return self.row


class PolicyAuditServiceTests(unittest.TestCase):
    def setUp(self):
        self.user = {"tenant_id": "acme", "is_active": True}

    def test_scopes_a_policy_lookup_to_the_authorized_tenant(self):
        connection = FakeConnection(row={"id": "report-1"})

        audit = get_policy_audit(connection, self.user, "acme", "report-1")

        self.assertEqual(audit["id"], "report-1")
        self.assertIn("tenant_id = ?", connection.query)
        self.assertEqual(connection.parameters, ("report-1", "acme"))

    def test_parameterizes_and_bounds_section_audits(self):
        connection = FakeConnection(rows=[{"id": "report-1", "score": 0.8}])

        summary = build_policy_audit_summary(
            connection, self.user, "acme", "leave' OR 1=1 --"
        )

        self.assertEqual(summary["count"], 1)
        self.assertIn("section = ?", connection.query)
        self.assertIn("LIMIT ?", connection.query)
        self.assertEqual(
            connection.parameters, ("acme", "leave' OR 1=1 --", MAX_AUDIT_RESULTS)
        )

    def test_rejects_another_tenants_export(self):
        with self.assertRaises(ValueError):
            get_exported_policy_titles(self.user, "acme", "other/audit.json")

    def test_reads_titles_from_a_valid_export(self):
        payload = {"policies": [{"title": "Annual leave"}]}
        with patch("app.policy_audit_service.read_exported_report", return_value=json.dumps(payload)):
            titles = get_exported_policy_titles(self.user, "acme", "acme/audit.json")

        self.assertEqual(titles, ["Annual leave"])


if __name__ == "__main__":
    unittest.main()
