from __future__ import annotations

TASK_TYPES = {"typed", "mcq"}
TEXT_FIELDS = ("goal", "context", "given")
LIST_FIELDS = ("accepts", "constraints", "trains")
CHECK_KEYS = {
    "cwd",
    "exists",
    "not_exists",
    "contains",
    "file_equals",
    "absent",
    "last_stdout_contains",
    "last_stdout_contains_all",
    "last_stdout_not_contains",
    "last_stdout_equals",
    "answer_index",
}


def validate(atoms: dict, worlds: dict, tasks: list) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()

    for task in tasks:
        tid = task.get("id")
        if not tid:
            errors.append("task without id")
            continue
        if tid in seen:
            errors.append(f"{tid}: duplicate id")
        seen.add(tid)

        if task.get("primary_atom") not in atoms:
            errors.append(f"{tid}: unknown atom {task.get('primary_atom')}")
        if task.get("type") not in TASK_TYPES:
            errors.append(f"{tid}: unknown type {task.get('type')}")
        if isinstance(task.get("world"), str) and task["world"] not in worlds:
            errors.append(f"{tid}: unknown world {task['world']}")

        spec = task.get("check") or {}
        if not spec:
            errors.append(f"{tid}: empty check")
        unknown = set(spec) - CHECK_KEYS
        if unknown:
            errors.append(f"{tid}: unknown check keys {sorted(unknown)}")
        if "file_equals" in spec and (not isinstance(spec["file_equals"], dict) or
                not all(isinstance(k, str) and isinstance(v, str) for k, v in spec["file_equals"].items())):
            errors.append(f"{tid}: file_equals must map paths to strings")
        if "last_stdout_equals" in spec and not isinstance(spec["last_stdout_equals"], str):
            errors.append(f"{tid}: last_stdout_equals must be a string")
        if "last_stdout_contains_all" in spec and (not isinstance(spec["last_stdout_contains_all"], list) or
                not all(isinstance(v, str) for v in spec["last_stdout_contains_all"])):
            errors.append(f"{tid}: last_stdout_contains_all must be a list of strings")

        if not task.get("hints"):
            errors.append(f"{tid}: no hints")
        if "help_hint" in task:
            if not isinstance(task["help_hint"], bool):
                errors.append(f"{tid}: help_hint must be true or false")
            elif task["help_hint"]:
                first = (task.get("hints") or [""])[0]
                if "--help" not in first and "help " not in first:
                    errors.append(f"{tid}: help_hint needs a help pointer in the first hint")
        if not task.get("prompt"):
            errors.append(f"{tid}: no prompt")
        for field in TEXT_FIELDS:
            if field in task and not isinstance(task[field], str):
                errors.append(f"{tid}: {field} must be a string")
        for field in LIST_FIELDS:
            if field in task and not isinstance(task[field], list):
                errors.append(f"{tid}: {field} must be a list")

        options = task.get("options") or []
        if task.get("type") == "mcq":
            index = spec.get("answer_index")
            if not isinstance(index, int) or not 0 <= index < len(options):
                errors.append(f"{tid}: bad answer_index")
        elif "answer_index" in spec:
            errors.append(f"{tid}: answer_index on non-mcq task")

    for name, atom in atoms.items():
        if atom.get("domain") + "." + atom.get("op") != name:
            errors.append(f"atom {name}: name does not match domain and op")

    return errors
