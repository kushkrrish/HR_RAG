import unittest
from unittest.mock import patch

from app.policy_audit_service import build_policy_audit_summary


class PolicyAuditServiceTests(unittest.TestCase):
    def setUp(self):
        self.user = {"tenant_id": "acme", "is_active": True}

    @patch("app.policy_audit_service.list_section_audits")
    def test_builds_a_summary_for_a_section(self, list_section_audits):
        list_section_audits.return_value = [
            {"id": "report-1", "score": 0.8},
            {"id": "report-2", "score": 1.0},
        ]

        summary = build_policy_audit_summary(
            object(), self.user, "acme", "leave-policy"
        )

        self.assertEqual(summary["section"], "leave-policy")
        self.assertEqual(summary["count"], 2)
        self.assertEqual(summary["average_score"], 0.9)
        list_section_audits.assert_called_once_with(
            unittest.mock.ANY, self.user, "acme", "leave-policy"
        )

    @patch("app.policy_audit_service.list_section_audits")
    def test_accepts_a_user_supplied_section(self, list_section_audits):
        list_section_audits.return_value = [{"id": "report-1", "score": 0.5}]

        summary = build_policy_audit_summary(
            object(), self.user, "acme", "benefits"
        )

        self.assertEqual(summary["count"], 1)


if __name__ == "__main__":
    unittest.main()
