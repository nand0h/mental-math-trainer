from mental_math_trainer.game import GameConfig, run_round
from mental_math_trainer.questions import DIGIT_MODES


def main() -> None:
    print("Mental Math Trainer")
    print()

    mode = choose_mode()
    total_questions = choose_question_count()

    config = GameConfig(mode=mode, total_questions=total_questions)
    score = run_round(config)

    print()
    print("Round complete.")
    print(f"Score: {score.correct}/{score.attempted}")
    print(f"Accuracy: {score.accuracy:.0%}")


def choose_mode() -> str:
    print("Choose a multiplication mode:")
    for index, mode in enumerate(DIGIT_MODES, start=1):
        left_digits, right_digits = DIGIT_MODES[mode]
        print(f"{index}. {left_digits} digit x {right_digits} digit")

    while True:
        choice = input("> ").strip()

        if choice.isdigit():
            index = int(choice) - 1
            modes = list(DIGIT_MODES)
            if 0 <= index < len(modes):
                return modes[index]

        if choice in DIGIT_MODES:
            return choice

        print("Please choose one of the listed options.")


def choose_question_count() -> int:
    while True:
        raw_count = input("How many questions? ").strip()
        if raw_count.isdigit() and int(raw_count) > 0:
            return int(raw_count)

        print("Please enter a positive whole number.")


if __name__ == "__main__":
    main()
