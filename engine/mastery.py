from __future__ import annotations

import math

THRESHOLD = 0.75
MAX_SE = 0.10
HINT_WEIGHTS = {0: 1.0, 1: 0.6, 2: 0.25, 3: 0.0}


class Mastery:
    """Beta posterior per skill atom."""

    def __init__(self, atoms) -> None:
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

    def se(self, atom: str) -> float:
        a, b = self.state[atom]
        n = a + b
        return math.sqrt(a * b / (n * n * (n + 1)))

    def mastered(self, atom: str) -> bool:
        return self.mean(atom) >= THRESHOLD and self.se(atom) <= MAX_SE

    def level_logit(self, atom: str) -> float:
        m = min(max(self.mean(atom), 1e-6), 1 - 1e-6)
        return math.log(m / (1 - m))
