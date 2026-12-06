import unittest

from hr_assistant.answer_format import truncate_answer


class TruncateAnswerTests(unittest.TestCase):
    def test_short_answer_is_unchanged(self):
        answer = "Paid leave is available according to company policy."

        self.assertEqual(truncate_answer(answer, 100), answer)

    def test_answer_is_truncated_at_a_word_boundary(self):
        answer = "Annual leave starts with 12 paid days."

        truncated = truncate_answer(answer, 20)

        self.assertEqual(truncated, "Annual leave...")
        self.assertLessEqual(len(truncated), 20)

    def test_zero_length_returns_empty_string(self):
        self.assertEqual(truncate_answer("Answer", 0), "")

    def test_negative_length_is_rejected(self):
        with self.assertRaises(ValueError):
            truncate_answer("Answer", -1)


if __name__ == "__main__":
    unittest.main()
