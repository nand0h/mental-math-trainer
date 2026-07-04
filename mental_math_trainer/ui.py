from __future__ import annotations

import time
import tkinter as tk
from tkinter import ttk

from mental_math_trainer.questions import DIGIT_MODES, Question, generate_question
from mental_math_trainer.scoring import Score


class MentalMathApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        self.title("Mental Math Trainer")
        self.minsize(760, 520)

        self.mode_var = tk.StringVar(value="2x1")
        self.round_size_var = tk.IntVar(value=10)
        self.answer_var = tk.StringVar()
        self.feedback_var = tk.StringVar(value="Choose a mode and start practicing.")
        self.question_var = tk.StringVar(value="Ready?")
        self.progress_var = tk.StringVar(value="Question 0 of 10")
        self.round_score_var = tk.StringVar(value="0/0")
        self.session_score_var = tk.StringVar(value="0/0")
        self.accuracy_var = tk.StringVar(value="0%")
        self.timer_var = tk.StringVar(value="0.0s")
        self.average_time_var = tk.StringVar(value="No answers yet")
        self.best_time_var = tk.StringVar(value="No answers yet")

        self.round_score = Score()
        self.session_score = Score()
        self.current_question: Question | None = None
        self.current_question_number = 0
        self.question_started_at: float | None = None
        self.answer_times: list[float] = []
        self.round_active = False

        self._configure_style()
        self._build_layout()
        self._update_timer()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 11))
        style.configure("Title.TLabel", font=("Segoe UI", 26, "bold"))
        style.configure("Question.TLabel", font=("Segoe UI", 44, "bold"))
        style.configure("Metric.TLabel", font=("Segoe UI", 20, "bold"))
        style.configure("Mode.TRadiobutton", padding=(8, 6))
        style.configure("Primary.TButton", font=("Segoe UI", 11, "bold"), padding=(16, 10))

    def _build_layout(self) -> None:
        container = ttk.Frame(self, padding=24)
        container.grid(row=0, column=0, sticky="nsew")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=3)
        container.columnconfigure(1, weight=2)
        container.rowconfigure(1, weight=1)

        header = ttk.Frame(container)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="Mental Math Trainer", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(header, text="Reset Tab", command=self.reset_session).grid(row=0, column=1, sticky="e")

        practice = ttk.Frame(container, padding=(0, 0, 24, 0))
        practice.grid(row=1, column=0, sticky="nsew")
        practice.columnconfigure(0, weight=1)

        controls = ttk.Frame(practice)
        controls.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        controls.columnconfigure(0, weight=1)

        mode_box = ttk.LabelFrame(controls, text="Mode", padding=10)
        mode_box.grid(row=0, column=0, sticky="ew", padx=(0, 14))
        for index, mode in enumerate(DIGIT_MODES):
            left_digits, right_digits = DIGIT_MODES[mode]
            label = f"{left_digits} x {right_digits} digits"
            ttk.Radiobutton(
                mode_box,
                text=label,
                value=mode,
                variable=self.mode_var,
                style="Mode.TRadiobutton",
            ).grid(row=0, column=index, sticky="w")

        count_box = ttk.LabelFrame(controls, text="Round", padding=10)
        count_box.grid(row=0, column=1, sticky="e")
        ttk.Spinbox(count_box, from_=1, to=100, textvariable=self.round_size_var, width=6).grid(
            row=0, column=0, sticky="e"
        )

        ttk.Label(practice, textvariable=self.progress_var).grid(row=1, column=0, sticky="w")
        ttk.Label(practice, textvariable=self.question_var, style="Question.TLabel").grid(
            row=2, column=0, sticky="ew", pady=(26, 20)
        )

        answer_row = ttk.Frame(practice)
        answer_row.grid(row=3, column=0, sticky="ew")
        answer_row.columnconfigure(0, weight=1)

        answer_entry = ttk.Entry(answer_row, textvariable=self.answer_var, font=("Segoe UI", 22), justify="center")
        answer_entry.grid(row=0, column=0, sticky="ew", padx=(0, 12), ipady=8)
        answer_entry.bind("<Return>", self.submit_answer)
        self.answer_entry = answer_entry

        ttk.Button(answer_row, text="Submit", command=self.submit_answer, style="Primary.TButton").grid(
            row=0, column=1, sticky="e"
        )

        button_row = ttk.Frame(practice)
        button_row.grid(row=4, column=0, sticky="ew", pady=(18, 16))
        ttk.Button(button_row, text="Start Round", command=self.start_round, style="Primary.TButton").grid(
            row=0, column=0, sticky="w", padx=(0, 10)
        )
        ttk.Button(button_row, text="Skip", command=self.skip_question).grid(row=0, column=1, sticky="w")

        ttk.Label(practice, textvariable=self.feedback_var, wraplength=460).grid(row=5, column=0, sticky="w")

        tab = ttk.Frame(container)
        tab.grid(row=1, column=1, sticky="nsew")
        tab.columnconfigure(0, weight=1)

        score_box = ttk.LabelFrame(tab, text="Running Tab", padding=16)
        score_box.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        score_box.columnconfigure((0, 1), weight=1)

        self._metric(score_box, "Round", self.round_score_var, 0, 0)
        self._metric(score_box, "Session", self.session_score_var, 0, 1)
        self._metric(score_box, "Accuracy", self.accuracy_var, 2, 0)
        self._metric(score_box, "Current Time", self.timer_var, 2, 1)

        time_box = ttk.LabelFrame(tab, text="Pace", padding=16)
        time_box.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        time_box.columnconfigure(1, weight=1)
        ttk.Label(time_box, text="Average").grid(row=0, column=0, sticky="w", pady=(0, 8))
        ttk.Label(time_box, textvariable=self.average_time_var).grid(row=0, column=1, sticky="e", pady=(0, 8))
        ttk.Label(time_box, text="Best").grid(row=1, column=0, sticky="w")
        ttk.Label(time_box, textvariable=self.best_time_var).grid(row=1, column=1, sticky="e")

        history_box = ttk.LabelFrame(tab, text="Recent Answers", padding=10)
        history_box.grid(row=2, column=0, sticky="nsew")
        tab.rowconfigure(2, weight=1)
        history_box.columnconfigure(0, weight=1)
        history_box.rowconfigure(0, weight=1)

        columns = ("problem", "answer", "time")
        self.history = ttk.Treeview(history_box, columns=columns, show="headings", height=8)
        self.history.heading("problem", text="Problem")
        self.history.heading("answer", text="Result")
        self.history.heading("time", text="Time")
        self.history.column("problem", width=110, anchor="w")
        self.history.column("answer", width=90, anchor="center")
        self.history.column("time", width=70, anchor="e")
        self.history.grid(row=0, column=0, sticky="nsew")

    def _metric(self, parent: ttk.Frame, label: str, variable: tk.StringVar, row: int, column: int) -> None:
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=column, sticky="ew", padx=4, pady=6)
        ttk.Label(frame, text=label).grid(row=0, column=0, sticky="w")
        ttk.Label(frame, textvariable=variable, style="Metric.TLabel").grid(row=1, column=0, sticky="w")

    def start_round(self) -> None:
        total_questions = max(1, self.round_size_var.get())
        self.round_size_var.set(total_questions)
        self.round_score = Score()
        self.current_question_number = 0
        self.round_active = True
        self.feedback_var.set("Round started.")
        self._next_question()

    def submit_answer(self, event: tk.Event | None = None) -> None:
        if not self.round_active or self.current_question is None:
            self.start_round()
            return

        raw_answer = self.answer_var.get().strip()
        if raw_answer == "":
            self.feedback_var.set("Enter an answer first.")
            return

        elapsed = self._elapsed_for_current_question()
        is_correct = raw_answer == str(self.current_question.answer)
        self._record_answer(is_correct, raw_answer, elapsed)

        if self.current_question_number >= self.round_size_var.get():
            self.round_active = False
            self.current_question = None
            self.question_started_at = None
            self.question_var.set("Round complete")
            self.progress_var.set(f"Question {self.round_size_var.get()} of {self.round_size_var.get()}")
            self.feedback_var.set(
                f"Finished with {self.round_score.correct}/{self.round_score.attempted} correct."
            )
            self.answer_var.set("")
            return

        self._next_question()

    def skip_question(self) -> None:
        if not self.round_active or self.current_question is None:
            self.feedback_var.set("Start a round first.")
            return

        elapsed = self._elapsed_for_current_question()
        self._record_answer(False, "skipped", elapsed)
        if self.current_question_number >= self.round_size_var.get():
            self.round_active = False
            self.current_question = None
            self.question_started_at = None
            self.question_var.set("Round complete")
            self.feedback_var.set("Round complete.")
            self.answer_var.set("")
            return

        self._next_question()

    def reset_session(self) -> None:
        self.round_score = Score()
        self.session_score = Score()
        self.current_question = None
        self.current_question_number = 0
        self.question_started_at = None
        self.answer_times.clear()
        self.round_active = False
        self.answer_var.set("")
        self.feedback_var.set("Tab reset.")
        self.question_var.set("Ready?")
        self.progress_var.set(f"Question 0 of {self.round_size_var.get()}")
        for item in self.history.get_children():
            self.history.delete(item)
        self._refresh_scores()

    def _next_question(self) -> None:
        self.current_question_number += 1
        self.current_question = generate_question(self.mode_var.get())
        self.question_started_at = time.perf_counter()
        self.answer_var.set("")
        self.question_var.set(f"{self.current_question.left} x {self.current_question.right}")
        self.progress_var.set(f"Question {self.current_question_number} of {self.round_size_var.get()}")
        self.answer_entry.focus_set()
        self._refresh_scores()

    def _record_answer(self, is_correct: bool, raw_answer: str, elapsed: float) -> None:
        if self.current_question is None:
            return

        self.round_score.record(is_correct)
        self.session_score.record(is_correct)
        self.answer_times.append(elapsed)

        result = "Correct" if is_correct else f"{raw_answer} -> {self.current_question.answer}"
        problem = f"{self.current_question.left} x {self.current_question.right}"
        self.history.insert("", 0, values=(problem, result, f"{elapsed:.1f}s"))

        if is_correct:
            self.feedback_var.set(f"Correct in {elapsed:.1f}s.")
        else:
            self.feedback_var.set(f"Not quite. The answer was {self.current_question.answer}.")

        self._refresh_scores()

    def _refresh_scores(self) -> None:
        self.round_score_var.set(f"{self.round_score.correct}/{self.round_score.attempted}")
        self.session_score_var.set(f"{self.session_score.correct}/{self.session_score.attempted}")
        self.accuracy_var.set(f"{self.session_score.accuracy:.0%}")

        if self.answer_times:
            average = sum(self.answer_times) / len(self.answer_times)
            best = min(self.answer_times)
            self.average_time_var.set(f"{average:.1f}s")
            self.best_time_var.set(f"{best:.1f}s")
        else:
            self.average_time_var.set("No answers yet")
            self.best_time_var.set("No answers yet")

    def _elapsed_for_current_question(self) -> float:
        if self.question_started_at is None:
            return 0.0
        return time.perf_counter() - self.question_started_at

    def _update_timer(self) -> None:
        if self.round_active and self.question_started_at is not None:
            self.timer_var.set(f"{self._elapsed_for_current_question():.1f}s")
        else:
            self.timer_var.set("0.0s")

        self.after(100, self._update_timer)


def main() -> None:
    app = MentalMathApp()
    app.mainloop()
