from dataclasses import dataclass


@dataclass
class Score:
    attempted: int = 0
    correct: int = 0

    def record(self, is_correct: bool) -> None:
        self.attempted += 1
        if is_correct:
            self.correct += 1

    @property
    def accuracy(self) -> float:
        if self.attempted == 0:
            return 0.0

        return self.correct / self.attempted
