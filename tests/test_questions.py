import unittest

from mental_math_trainer.questions import DIGIT_MODES, Question, generate_question, random_number_with_digits


class QuestionTests(unittest.TestCase):
    def test_question_answer_is_product(self) -> None:
        question = Question(left=12, right=3)

        self.assertEqual(question.answer, 36)

    def test_random_number_has_requested_digits(self) -> None:
        for digit_count in (1, 2, 3):
            number = random_number_with_digits(digit_count)

            self.assertGreaterEqual(number, 10 ** (digit_count - 1))
            self.assertLessEqual(number, 10**digit_count - 1)

    def test_random_number_rejects_non_positive_digit_count(self) -> None:
        with self.assertRaises(ValueError):
            random_number_with_digits(0)

    def test_generate_question_uses_known_modes(self) -> None:
        for mode, (left_digits, right_digits) in DIGIT_MODES.items():
            question = generate_question(mode)

            self.assertGreaterEqual(question.left, 10 ** (left_digits - 1))
            self.assertLessEqual(question.left, 10**left_digits - 1)
            self.assertGreaterEqual(question.right, 10 ** (right_digits - 1))
            self.assertLessEqual(question.right, 10**right_digits - 1)


if __name__ == "__main__":
    unittest.main()
