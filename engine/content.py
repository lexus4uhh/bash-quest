from __future__ import annotations

import copy
import json

from engine.config import CONTENT_DIR


def _load(name: str) -> dict:
    with open(CONTENT_DIR / name, encoding="utf-8") as f:
        return json.load(f)


def load_content() -> tuple[dict, dict, list]:
    atoms = _load("atoms.json")["atoms"]
    worlds = _load("worlds.json")["worlds"]
    tasks = _load("tasks.json")["tasks"]
    return atoms, worlds, tasks


def load_task(task_id: str) -> dict:
    _, _, tasks = load_content()
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise KeyError(task_id)


def resolve_world(task: dict, worlds: dict) -> dict:
    raw = task.get("world")
    if isinstance(raw, str):
        world = copy.deepcopy(worlds[raw])
    elif isinstance(raw, dict):
        world = copy.deepcopy(raw)
    else:
        world = {"cwd": "", "tree": {}}

    patch = task.get("patch") or {}
    if "cwd" in patch:
        world["cwd"] = patch["cwd"]
    if "tree" in patch:
        _merge_tree(world.setdefault("tree", {}), patch["tree"])
    for rel in patch.get("delete", []):
        _delete_path(world.setdefault("tree", {}), rel)
    world.setdefault("cwd", "")
    world.setdefault("tree", {})
    return world


def _merge_tree(dst: dict, src: dict) -> None:
    for key, value in src.items():
        if isinstance(value, dict) and isinstance(dst.get(key), dict):
            _merge_tree(dst[key], value)
        else:
            dst[key] = value


def _delete_path(tree: dict, rel: str) -> None:
    parts = [p for p in rel.split("/") if p]
    if not parts:
        return
    node = tree
    for part in parts[:-1]:
        node = node.get(part)
        if not isinstance(node, dict):
            return
    node.pop(parts[-1], None)


def materialize(tree: dict, root) -> None:
    for name, value in tree.items():
        path = root / name
        if isinstance(value, str):
            path.write_text(value, encoding="utf-8")
        elif isinstance(value, dict) and "$link" in value:
            path.symlink_to(value["$link"])
        elif isinstance(value, dict) and "$file" in value:
            path.write_text(value["$file"], encoding="utf-8")
            path.chmod(int(value.get("mode", "644"), 8))
        else:
            path.mkdir(parents=True, exist_ok=True)
            materialize(value, path)
