from dataclasses import dataclass
from random import randint


DIGIT_MODES = {
    "2x1": (2, 1),
    "2x2": (2, 2),
    "3x2": (3, 2),
    "3x3": (3, 3),
}


@dataclass(frozen=True)
class Question:
    left: int
    right: int

    @property
    def answer(self) -> int:
        return self.left * self.right


def generate_question(mode: str) -> Question:
    left_digits, right_digits = DIGIT_MODES[mode]

    return Question(
        left=random_number_with_digits(left_digits),
        right=random_number_with_digits(right_digits),
    )


def random_number_with_digits(digit_count: int) -> int:
    if digit_count < 1:
        raise ValueError("digit_count must be at least 1")

    lower_bound = 10 ** (digit_count - 1)
    upper_bound = (10**digit_count) - 1

    return randint(lower_bound, upper_bound)
