import unittest

from app.policy_export_service import build_export_filename


class BuildExportFilenameTests(unittest.TestCase):
    def test_normalizes_a_valid_label(self):
        self.assertEqual(build_export_filename(" Quarterly_Policy-Export "), "quarterly_policy-export.json")

    def test_rejects_path_like_labels(self):
        with self.assertRaises(ValueError):
            build_export_filename("../payroll")

    def test_rejects_empty_labels(self):
        with self.assertRaises(ValueError):
            build_export_filename("   ")


if __name__ == "__main__":
    unittest.main()
