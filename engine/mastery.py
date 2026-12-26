from __future__ import annotations

import math
from statistics import median

THRESHOLD = 0.75

HINT_WEIGHTS = {0: 1.0, 1: 0.6, 2: 0.25, 3: 0.0}


class Mastery:
    """Beta posterior per skill atom."""

    def __init__(self, atoms, tasks=()) -> None:
        self.independent = {name: set() for name in atoms}
        self.qualifying = {name: set() for name in atoms}
        for name in atoms:
            levels = [t["difficulty"] for t in tasks if t["primary_atom"] == name]
            if levels:
                medium = median(levels)
                self.qualifying[name] = {
                    t["id"] for t in tasks
                    if t["primary_atom"] == name and t["difficulty"] >= medium
                }
        self.state = {name: [1.0, 1.0] for name in atoms}

    def update(self, atom: str, correct: bool, hints_used: int = 0) -> None:
        weight = HINT_WEIGHTS[min(hints_used, 3)]
        if correct and weight == 0:
            return
        weight = weight if correct else 1.0
        self.state[atom][0 if correct else 1] += weight

    def mean(self, atom: str) -> float:
        a, b = self.state[atom]
        return a / (a + b)

    def record_first_check(self, task: dict, correct: bool, hints_used: int) -> None:
        atom = task["primary_atom"]
        self.update(atom, correct, hints_used)
        if correct and not hints_used:
            self.independent[atom].add(task["id"])

    def mastered(self, atom: str) -> bool:
        solved = self.independent[atom]
        return len(solved) >= 2 and bool(solved & self.qualifying[atom])

    def level_logit(self, atom: str) -> float:
        m = min(max(self.mean(atom), 1e-6), 1 - 1e-6)
        return math.log(m / (1 - m))
