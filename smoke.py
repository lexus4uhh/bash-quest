from __future__ import annotations

from engine.checker import check
from engine.content import load_content, resolve_world
from engine.sandbox import Sandbox
from engine.validate import validate


def solution_of(task: dict) -> str | None:
    for hint in reversed(task["hints"]):
        if hint.startswith("Введи:"):
            return hint.split(":", 1)[1].strip()
    return None


def main() -> int:
    atoms, worlds, tasks = load_content()
    errors = validate(atoms, worlds, tasks)
    if errors:
        print("content errors:")
        for error in errors:
            print(" -", error)
        return 1

    failed = 0
    with Sandbox() as sandbox:
        for task in tasks:
            world = resolve_world(task, worlds)
            sandbox.prepare(world["tree"], world["cwd"])

            before, _ = check(sandbox, task, "")
            if before:
                print(f"{task['id']}: FAIL check passes before any command")
                failed += 1
                continue

            if task["type"] == "mcq":
                ok, message = check(sandbox, task, "", task["check"]["answer_index"])
            else:
                command = solution_of(task)
                result = sandbox.run(command)
                ok, message = check(sandbox, task, result["stdout"])

            if ok:
                print(f"{task['id']}: ok")
            else:
                print(f"{task['id']}: FAIL {message}")
                failed += 1

    print(f"{len(tasks) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
