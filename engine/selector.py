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


def explain_choice(task: dict, previous: dict | None, mastery: Mastery, seen: set, tasks: list) -> str:
    atom = task["primary_atom"]
    if not seen:
        return "Начнём с задания, для которого модель оценивает шанс успеха ближе всего к 50%."
    if previous and previous["primary_atom"] == atom:
        if task["difficulty"] < previous["difficulty"]:
            return "Закрепим тот же навык на задаче попроще."
        if task["difficulty"] > previous["difficulty"]:
            return "Продолжим тренировать тот же навык на задаче посложнее."
        return "Закрепим тот же навык на задаче такой же сложности."
    if not any(t["id"] in seen and t["primary_atom"] == atom for t in tasks):
        return "Попробуем новый навык. По нему ещё нет результатов."
    if not mastery.independent[atom]:
        return "Вернёмся к этой теме. Пока нет решений с первой попытки без подсказок."
    return "Проверим, получается ли решать задачи по этой теме самостоятельно."
