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
        if not sandbox.exists(rel):
            return False, f"Нет файла или папки: {rel}"

    for rel in spec.get("not_exists", []):
        if sandbox.exists(rel):
            return False, f"Лишнее: {rel} всё ещё существует."

    for rel, text in (spec.get("contains") or {}).items():
        content = sandbox.read(rel)
        if content is None or text not in content:
            return False, f"В файле {rel} нет нужного текста."

    for rel, text in (spec.get("file_equals") or {}).items():
        if sandbox.read(rel) != text:
            return False, f"Содержимое файла {rel} отличается от ожидаемого."

    for rel, text in (spec.get("absent") or {}).items():
        content = sandbox.read(rel)
        if content is not None and text in content:
            return False, f"В файле {rel} остался лишний текст."

    required = spec.get("last_stdout_contains")
    if required and required not in stdout:
        return False, "В выводе команды нет того, что нужно."

    if any(text not in stdout for text in spec.get("last_stdout_contains_all", [])):
        return False, "В выводе команды нет того, что нужно."

    forbidden = spec.get("last_stdout_not_contains")
    if forbidden and forbidden in stdout:
        return False, "В выводе лишнее."

    if "last_stdout_equals" in spec and stdout != spec["last_stdout_equals"]:
        return False, "Вывод отличается от ожидаемого."

    return True, "Верно!"
