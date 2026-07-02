import unittest

from mental_math_trainer.questions import DIGIT_MODES, Question, generate_question, random_number_with_digits


class QuestionTests(unittest.TestCase):
    def test_answer_multiplies_left_and_right_numbers(self) -> None:
        question = Question(left=47, right=83)

        self.assertEqual(question.answer, 3901)

    def test_random_number_has_requested_digit_count(self) -> None:
        for digit_count in [1, 2, 3]:
            number = random_number_with_digits(digit_count)

            self.assertGreaterEqual(number, 10 ** (digit_count - 1))
            self.assertLessEqual(number, (10**digit_count) - 1)

    def test_generate_question_matches_requested_mode(self) -> None:
        for mode, (left_digits, right_digits) in DIGIT_MODES.items():
            question = generate_question(mode)

            self.assertEqual(len(str(question.left)), left_digits)
            self.assertEqual(len(str(question.right)), right_digits)


if __name__ == "__main__":
    unittest.main()
