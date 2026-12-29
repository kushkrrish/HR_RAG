import unittest
from unittest.mock import Mock, patch

from app.services.hr_compliance_service import build_compliance_review


class FakeConnection:
    def execute(self, query, parameters):
        return self

    def fetchall(self):
        return [{"employee_id": "emp-1", "salary_band": "B3"}]


class HrComplianceServiceTests(unittest.TestCase):
    def setUp(self):
        self.user = {
            "tenant_id": "acme",
            "is_active": True,
            "department_ids": ["engineering"],
        }

    @patch("app.services.hr_compliance_service.get_allowed_department_ids")
    @patch("app.services.hr_compliance_service.build_employee_filter")
    def test_builds_a_compliance_review(self, build_employee_filter, allowed_departments):
        allowed_departments.return_value = {"engineering"}
        build_employee_filter.return_value = ("employee_id IN (?)", ("emp-1",))
        vector_store = Mock()
        vector_store.search.return_value = [{"content": "Leave policy", "score": 0.9}]
        llm_client = Mock()
        llm_client.generate.return_value = "Employee is within the salary band."

        review = build_compliance_review(
            FakeConnection(),
            vector_store,
            llm_client,
            self.user,
            "acme",
            "engineering",
            ["emp-1"],
            "Can I take leave?",
            {"email": "employee@example.com", "salary": 90000},
            10,
        )

        self.assertEqual(review["audits"][0]["employee_id"], "emp-1")
        self.assertEqual(review["answer"], "Employee is within the salary band.")
        vector_store.search.assert_called_once()


if __name__ == "__main__":
    unittest.main()
