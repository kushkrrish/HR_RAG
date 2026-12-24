import json
import unittest
from unittest.mock import patch

from app.policy_preview_service import (
    list_tenant_policy_matches,
    summarize_exported_policy_search,
)


class FakeConnection:
    def __init__(self):
        self.query = None
        self.parameters = None

    def execute(self, query, parameters):
        self.query = query
        self.parameters = parameters
        return self

    def fetchall(self):
        return [{"id": "policy-1", "title": "Leave", "score": 0.9, "meta": "{}"}]


class PolicyPreviewServiceTests(unittest.TestCase):
    def setUp(self):
        self.user = {"tenant_id": "acme", "is_active": True}

    def test_lists_matches_for_an_authorized_tenant(self):
        connection = FakeConnection()

        records = list_tenant_policy_matches(connection, self.user, "acme", "leave' OR 1=1 --")

        self.assertEqual(records[0]["id"], "policy-1")
        self.assertIn("section = ?", connection.query)
        self.assertEqual(connection.parameters, ("acme", "leave' OR 1=1 --"))

    def test_summarizes_an_exported_search(self):
        payload = {
            "query": "annual leave",
            "policies": [{"score": 0.8, "source": "handbook", "section": "Leave"}],
        }
        with patch("app.policy_preview_service.read_exported_report", return_value=json.dumps(payload)):
            summary = summarize_exported_policy_search(
                self.user, "acme", "acme/annual-leave.json", 0, 10
            )

        self.assertEqual(summary["query"], "annual leave")
        self.assertEqual(summary["average_score"], 0.8)

    def test_rejects_another_tenants_export(self):
        with self.assertRaises(ValueError):
            summarize_exported_policy_search(
                self.user, "acme", "other/annual-leave.json", 0, 10
            )

    def test_rejects_empty_exported_results(self):
        with patch("app.policy_preview_service.read_exported_report", return_value='{"policies": []}'):
            with self.assertRaises(ValueError):
                summarize_exported_policy_search(
                    self.user, "acme", "acme/annual-leave.json", 0, 10
                )


if __name__ == "__main__":
    unittest.main()
