from __future__ import annotations

import math

from engine.mastery import THRESHOLD, Mastery


def success_probability(level: float, difficulty: float) -> float:
    return 1 / (1 + math.exp(-(level - difficulty)))


def _information(q: float) -> float:
    return q * (1 - q)


def next_task(tasks: list, mastery: Mastery, seen: set[str]) -> dict | None:
    best = None
    best_score = 0.0
    for task in tasks:
        atom = task["primary_atom"]
        if task["id"] in seen or mastery.mastered(atom):
            continue
        q = success_probability(mastery.level_logit(atom), task.get("difficulty", 0.0))
        score = max(0.0, THRESHOLD - mastery.mean(atom)) * _information(q)
        if score > best_score:
            best, best_score = task, score
    if best is not None:
        return best
    return _fallback(tasks, mastery, seen)


def _fallback(tasks: list, mastery: Mastery, seen: set[str]) -> dict | None:
    remaining = [t for t in tasks if t["id"] not in seen and not mastery.mastered(t["primary_atom"])]
    if remaining:
        return min(remaining, key=lambda t: mastery.mean(t["primary_atom"]))
    return None
