from __future__ import annotations

import pytest

from engine.checker import check
from engine.content import load_content, resolve_world
from engine.mastery import Mastery
from engine.sandbox import Sandbox
from engine.selector import next_task, success_probability
from engine.validate import validate

ATOMS, WORLDS, TASKS = load_content()


@pytest.fixture(scope="module")
def sandbox():
    with Sandbox() as box:
        yield box


def test_content_is_valid():
    assert validate(ATOMS, WORLDS, TASKS) == []


def test_resolve_world_merges_patch():
    task = {"world": "nav_basic", "patch": {"cwd": "docs", "tree": {"docs": {"new.txt": "x"}}}}
    world = resolve_world(task, WORLDS)
    assert world["cwd"] == "docs"
    assert world["tree"]["docs"]["new.txt"] == "x"
    assert world["tree"]["docs"]["notes.md"].startswith("# Заметки")
    assert "readme.txt" in world["tree"]


def test_resolve_world_deletes_path():
    task = {"world": "nav_basic", "patch": {"delete": ["docs/plan.txt"]}}
    world = resolve_world(task, WORLDS)
    assert "plan.txt" not in world["tree"]["docs"]


def test_sandbox_keeps_cwd_between_commands(sandbox):
    sandbox.prepare(WORLDS["nav_basic"]["tree"], "")
    sandbox.run("cd docs")
    assert sandbox.cwd == "docs"
    assert sandbox.run("pwd")["stdout"] == "/home/student/docs"


def test_sandbox_has_no_network(sandbox):
    sandbox.prepare({}, "")
    assert sandbox.run("getent hosts example.com")["exit_code"] != 0


def test_sandbox_applies_file_mode(sandbox):
    sandbox.prepare({"key": {"$file": "k", "mode": "600"}}, "")
    assert sandbox.run("stat -c %a key")["stdout"] == "600"


def test_checker_reports_wrong_cwd(sandbox):
    sandbox.prepare(WORLDS["nav_basic"]["tree"], "")
    ok, _ = check(sandbox, {"check": {"cwd": "docs"}})
    assert not ok


def test_checker_accepts_any_equivalent_solution(sandbox):
    sandbox.prepare(WORLDS["files_basic"]["tree"], "")
    task = {"check": {"exists": ["copy.txt"], "contains": {"copy.txt": "черновик"}}}
    sandbox.run("cat draft.txt > copy.txt")
    assert check(sandbox, task)[0]


def test_mastery_updates_with_hint_weight():
    mastery = Mastery({"NAV.K": {}})
    mastery.update("NAV.K", True, hints_used=3)
    assert mastery.mean("NAV.K") == 0.5
    mastery.update("NAV.K", True, hints_used=0)
    assert mastery.mean("NAV.K") > 0.5


def test_mastery_requires_confidence():
    mastery = Mastery({"A.B": {}})
    for _ in range(4):
        mastery.update("A.B", True)
    assert mastery.mean("A.B") == pytest.approx(5 / 6)
    assert not mastery.mastered("A.B")


def test_success_probability_is_half_when_levels_match():
    assert success_probability(0.0, 0.0) == pytest.approx(0.5)


def test_selector_prefers_weak_skill():
    mastery = Mastery({"NAV.K": {}, "FILE.K": {}})
    for _ in range(5):
        mastery.update("NAV.K", True)
    tasks = [
        {"id": "a", "primary_atom": "NAV.K", "difficulty": 0.0},
        {"id": "b", "primary_atom": "FILE.K", "difficulty": 0.0},
    ]
    assert next_task(tasks, mastery, set())["id"] == "b"


def test_validate_rejects_bad_detail_field():
    task = dict(TASKS[0], accepts="просто строка")
    errors = validate(ATOMS, WORLDS, [task])
    assert any("accepts must be a list" in error for error in errors)
    assert validate(ATOMS, WORLDS, TASKS) == []


def test_validate_requires_help_pointer_in_first_hint():
    task = dict(TASKS[0], help_hint=True, hints=["просто совет", "вторая", "Введи: x"])
    errors = validate(ATOMS, WORLDS, [task])
    assert any("help pointer" in error for error in errors)


def test_validate_rejects_non_bool_help_hint():
    task = dict(TASKS[0], help_hint="да")
    errors = validate(ATOMS, WORLDS, [task])
    assert any("help_hint must be" in error for error in errors)


def test_help_pointer_is_free_and_answer_hint_cancels_mastery():
    from engine.session import Session

    session = Session.__new__(Session)
    session.task = {"help_hint": True, "hints": ["look --help", "second", "Введи: x"]}
    session.hints = 0
    session.answer_shown = False

    session.hints = 1
    assert session.paid_hints() == 0

    session.hints = 2
    assert session.paid_hints() == 1

    session.hints = 3
    session.answer_shown = True
    assert session.paid_hints() == 3
