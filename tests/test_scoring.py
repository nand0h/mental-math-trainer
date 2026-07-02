import unittest

from mental_math_trainer.scoring import Score


class ScoreTests(unittest.TestCase):
    def test_new_score_starts_empty(self) -> None:
        score = Score()

        self.assertEqual(score.attempted, 0)
        self.assertEqual(score.correct, 0)
        self.assertEqual(score.accuracy, 0.0)

    def test_record_tracks_attempts_correct_answers_and_accuracy(self) -> None:
        score = Score()

        score.record(True)
        score.record(False)
        score.record(True)

        self.assertEqual(score.attempted, 3)
        self.assertEqual(score.correct, 2)
        self.assertAlmostEqual(score.accuracy, 2 / 3)


if __name__ == "__main__":
    unittest.main()
