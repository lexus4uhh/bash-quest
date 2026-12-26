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


def test_new_task_replaces_container_and_removes_background_processes(sandbox):
    sandbox.prepare({}, '')
    assert sandbox.run('touch /tmp/old-task; sleep 300 >/dev/null 2>&1 &')['exit_code'] == 0
    assert 'sleep 300' in sandbox.run('ps -eo args')['stdout']
    sandbox.prepare({}, '')
    assert 'sleep 300' not in sandbox.run('ps -eo args')['stdout']
    assert sandbox.run('test -e /tmp/old-task')['exit_code'] != 0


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


def test_exhausted_session_does_not_claim_mastery_or_crash(monkeypatch):
    from engine.session import Session

    session = Session()
    monkeypatch.setattr("engine.session.next_task", lambda *args: None)
    message = session.next_task()
    assert "закончились" in message
    assert "освоены" not in message
    assert "закончились" in session.task_text()
    assert "закончились" in session.submit("pwd")
    assert session.submit("/quit") == "__quit__"
    session.close()


def test_retry_is_logged_without_updating_mastery_twice(monkeypatch):
    from engine.session import Session

    session = Session()
    session.task = {"id": "example", "primary_atom": "NAV.K", "type": "typed"}
    rows = []
    monkeypatch.setattr("engine.session.check", lambda *args: (False, "wrong"))
    monkeypatch.setattr("engine.session.write_row", lambda **row: rows.append(row))
    session.verdict()
    state = session.mastery.state["NAV.K"][:]
    session.verdict()
    assert session.mastery.state["NAV.K"] == state
    assert [row["attempts"] for row in rows] == [1, 2]
    session.close()


def test_exact_stdout_rejects_extra_lines():
    task = {"check": {"last_stdout_equals": "first"}}
    assert check(None, task, "first")[0]
    assert not check(None, task, "first\nextra")[0]


def test_exact_file_check_rejects_modified_or_missing_original():
    class Files:
        def __init__(self, values):
            self.values = values

        def read(self, path):
            return self.values.get(path)

    task = {"check": {"file_equals": {"source": "text\n", "copy": "text\n"}}}
    assert check(Files({"source": "text\n", "copy": "text\n"}), task)[0]
    assert not check(Files({"copy": "text\n"}), task)[0]
    assert not check(Files({"source": "text\n", "copy": "text\nextra"}), task)[0]


def test_stdout_contains_all_requires_each_part():
    task = {"check": {"last_stdout_contains_all": ["monday.log", "ОШИБКА"]}}
    assert check(None, task, "monday.log: ОШИБКА")[0]
    assert not check(None, task, "monday.log")[0]


def test_validate_rejects_malformed_exact_checks():
    task = dict(TASKS[0], check={"file_equals": {"file": 1}, "last_stdout_contains_all": "text"})
    errors = validate(ATOMS, WORLDS, [task])
    assert any('file_equals must map' in e for e in errors)
    assert any('last_stdout_contains_all must be' in e for e in errors)


def test_sandbox_caps_output_and_kills_timed_out_command(sandbox):
    from engine.sandbox import OUTPUT_LIMIT
    sandbox.prepare({}, '')
    result = sandbox.run('yes x | head -c 400000')
    assert len(result['stdout'].encode()) <= OUTPUT_LIMIT
    assert 'output truncated' in result['stderr']
    result = sandbox.run('yes x | head -c 400000; mkdir docs; cd docs; false')
    assert result['exit_code'] == 1
    assert sandbox.cwd == 'docs'
    assert sandbox.run('pwd')['stdout'] == '/home/student/docs'
    timed = sandbox.run('sleep 30')
    assert timed['exit_code'] == 124
    assert 'timeout' in timed['stderr']
    assert 'sleep 30' not in sandbox.run('ps -eo args')['stdout']


def test_skip_is_logged_without_updating_mastery(monkeypatch):
    from engine.session import Session
    session = Session()
    session.task = {'id': 'example', 'primary_atom': 'NAV.K', 'type': 'typed'}
    rows = []
    monkeypatch.setattr('engine.session.write_row', lambda **row: rows.append(row))
    monkeypatch.setattr(session, 'next_task', lambda: 'next')
    before = session.mastery.state['NAV.K'][:]
    assert session.submit('/next') == 'next'
    assert rows[0]['check_message'] == 'skipped'
    assert rows[0]['correct'] == ''
    assert session.mastery.state['NAV.K'] == before
    session.close()


def test_failed_task_preparation_can_retry_without_marking_task_seen(monkeypatch):
    from engine.session import Session

    session = Session()
    task = TASKS[0]
    monkeypatch.setattr('engine.session.next_task', lambda *args: task)
    attempts = []

    def prepare(*args):
        attempts.append(True)
        if len(attempts) == 1:
            raise RuntimeError('docker unavailable')

    monkeypatch.setattr(session.sandbox, 'prepare', prepare)
    with pytest.raises(RuntimeError):
        session.next_task()
    assert session.task is None
    assert session.pending_task is task
    assert task['id'] not in session.seen
    assert 'задание' in session.next_task()
    assert session.task is task
    assert session.pending_task is None
    assert task['id'] in session.seen
    session.close()


def test_large_output_preserves_command_directory_and_status(monkeypatch, tmp_path):
    import subprocess
    import engine.sandbox as sandbox_module

    (tmp_path / 'docs').mkdir()
    box = Sandbox()
    monkeypatch.setattr(sandbox_module, 'VIRTUAL_HOME', str(tmp_path))
    monkeypatch.setattr(box, '_ensure_container', lambda: None)
    popen = subprocess.Popen
    monkeypatch.setattr(sandbox_module.subprocess, 'Popen',
                        lambda args, **kwargs: popen(['bash', '-c', args[-1]], **kwargs))
    try:
        result = box.run('head -c 400000 /dev/zero | tr "\\0" x; cd docs; false')
        assert len(result['stdout']) == sandbox_module.OUTPUT_LIMIT
        assert 'output truncated' in result['stderr']
        assert result['exit_code'] == 1
        assert box.cwd == 'docs'
        assert box.run('pwd')['stdout'] == str(tmp_path / 'docs')
    finally:
        box.close()


def test_independent_solutions_require_distinct_tasks_and_medium_difficulty():
    tasks = [{"id": str(i), "primary_atom": "A", "difficulty": i} for i in range(5)]
    mastery = Mastery({"A": {}}, tasks)
    for index in (0, 0, 1):
        mastery.record_first_check(tasks[index], True, 0)
    mastery.record_first_check(tasks[3], True, 1)
    mastery.record_first_check(tasks[4], False, 0)
    assert not mastery.mastered("A")
    mastery.record_first_check(tasks[2], True, 0)
    assert mastery.mastered("A")
    assert next_task(tasks, mastery, set()) is None


def test_perfect_route_can_master_every_skill():
    from engine.session import ATOMS

    mastery = Mastery(ATOMS, TASKS)
    seen = set()
    while task := next_task(TASKS, mastery, seen):
        seen.add(task["id"])
        mastery.record_first_check(task, True, 0)
    assert all(mastery.mastered(atom) for atom in ATOMS)


@pytest.mark.parametrize("correct, reason", [(True, "новый навык"), (False, "попроще")])
def test_session_explains_branch_after_first_check(monkeypatch, correct, reason):
    from engine.session import Session

    session = Session()
    monkeypatch.setattr(session.sandbox, "prepare", lambda *args: None)
    monkeypatch.setattr("engine.session.write_row", lambda **kwargs: None)
    monkeypatch.setattr("engine.session.check", lambda *args: (correct, "result"))
    assert "Почему эта задача?" in session.next_task()
    if session.task["type"] == "mcq":
        session.submit("1")
    session.verdict()
    assert reason in session.next_task()
    assert reason in session.task_text()
    session.close()
