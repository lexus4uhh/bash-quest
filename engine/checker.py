from __future__ import annotations

from engine.sandbox import Sandbox


def check(sandbox: Sandbox, task: dict, stdout: str = "", answer: int | None = None) -> tuple[bool, str]:
    spec = task.get("check") or {}

    if "answer_index" in spec:
        ok = answer == spec["answer_index"]
        return ok, "Верно!" if ok else "Неверно."

    if "cwd" in spec and sandbox.cwd != spec["cwd"].strip("/"):
        return False, "Ты не в той папке."

    for rel in spec.get("exists", []):
        if not sandbox.path(rel).exists():
            return False, f"Нет файла или папки: {rel}"

    for rel in spec.get("not_exists", []):
        if sandbox.path(rel).exists():
            return False, f"Лишнее: {rel} всё ещё существует."

    for rel, text in (spec.get("contains") or {}).items():
        path = sandbox.path(rel)
        if not path.is_file() or text not in path.read_text(encoding="utf-8", errors="replace"):
            return False, f"В файле {rel} нет нужного текста."

    for rel, text in (spec.get("absent") or {}).items():
        path = sandbox.path(rel)
        if path.is_file() and text in path.read_text(encoding="utf-8", errors="replace"):
            return False, f"В файле {rel} остался лишний текст."

    required = spec.get("last_stdout_contains")
    if required and required not in stdout:
        return False, "В выводе команды нет того, что нужно."

    forbidden = spec.get("last_stdout_not_contains")
    if forbidden and forbidden in stdout:
        return False, "В выводе лишнее."

    return True, "Верно!"
