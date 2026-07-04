from dataclasses import dataclass

from mental_math_trainer.questions import generate_question
from mental_math_trainer.scoring import Score


@dataclass(frozen=True)
class GameConfig:
    mode: str
    total_questions: int


def run_round(config: GameConfig) -> Score:
    score = Score()

    for question_number in range(1, config.total_questions + 1):
        question = generate_question(config.mode)
        print()
        print(f"Question {question_number}: {question.left} x {question.right} = ?")

        raw_answer = input("> ").strip()
        is_correct = raw_answer == str(question.answer)
        score.record(is_correct)

        if is_correct:
            print("Correct.")
        else:
            print(f"Not quite. The answer is {question.answer}.")

        print(f"Score: {score.correct}/{score.attempted}")

    return score
