import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app.policy_export_service import (
    build_export_filename,
    export_policy_search,
    validate_pagination,
)


class FakeRetriever:
    def __init__(self, matches):
        self.matches = matches
        self.calls = []

    def search(self, query, *, tenant_id, limit):
        self.calls.append((query, tenant_id, limit))
        return self.matches[:limit]


class BuildExportFilenameTests(unittest.TestCase):
    def test_normalizes_a_valid_label(self):
        self.assertEqual(build_export_filename(" Quarterly_Policy-Export "), "quarterly_policy-export.json")

    def test_rejects_path_like_labels(self):
        with self.assertRaises(ValueError):
            build_export_filename("../payroll")

    def test_rejects_empty_labels(self):
        with self.assertRaises(ValueError):
            build_export_filename("   ")


class PolicyExportTests(unittest.TestCase):
    def test_empty_result_is_exported_without_a_division_error(self):
        with TemporaryDirectory() as directory:
            retriever = FakeRetriever([])
            with patch("app.policy_export_service.get_export_dir", return_value=directory):
                result = export_policy_search(
                    retriever,
                    {"tenant_id": "acme", "is_active": True},
                    "acme",
                    "leave policy",
                    0,
                    10,
                    "leave-search",
                )

            self.assertEqual(result["download_key"], "acme/leave-search.json")
            exported = json.loads(Path(directory, "acme", "leave-search.json").read_text())
            self.assertIsNone(exported["average_score"])
            self.assertEqual(retriever.calls, [("leave policy", "acme", 11)])

    def test_pagination_rejects_invalid_values(self):
        for page, page_size in ((-1, 10), (0, 0), (True, 10), (0, 101)):
            with self.subTest(page=page, page_size=page_size):
                with self.assertRaises(ValueError):
                    validate_pagination(page, page_size)


if __name__ == "__main__":
    unittest.main()
