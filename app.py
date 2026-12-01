from __future__ import annotations

import time

import streamlit as st

from engine.checker import check
from engine.content import load_content, resolve_world
from engine.log import new_session, write_row
from engine.mastery import Mastery
from engine.sandbox import Sandbox
from engine.selector import next_task
from engine.validate import validate

st.set_page_config(page_title="Bash-Quest", layout="wide")

ATOMS, WORLDS, TASKS = load_content()
ERRORS = validate(ATOMS, WORLDS, TASKS)


def init_state() -> None:
    ss = st.session_state
    ss.setdefault("session", new_session())
    ss.setdefault("mastery", Mastery(ATOMS))
    ss.setdefault("seen", set())
    ss.setdefault("sandbox", Sandbox())
    ss.setdefault("task", None)
    ss.setdefault("output", "")
    ss.setdefault("result", None)
    ss.setdefault("hints", 0)
    ss.setdefault("attempts", 0)
    ss.setdefault("started", time.time())
    if ss.task is None:
        load_next()


def load_next() -> None:
    ss = st.session_state
    task = next_task(TASKS, ss.mastery, ss.seen)
    ss.task = task
    ss.hints = 0
    ss.attempts = 0
    ss.output = ""
    ss.result = None
    ss.started = time.time()
    if task is None:
        return
    ss.seen.add(task["id"])
    world = resolve_world(task, WORLDS)
    ss.sandbox.prepare(world["tree"], world["cwd"])


def sidebar() -> None:
    ss = st.session_state
    st.sidebar.title("Bash-Quest")
    st.sidebar.caption(f"сессия {ss.session}")
    st.sidebar.subheader("Навыки")
    for atom in ATOMS:
        st.sidebar.progress(
            min(ss.mastery.mean(atom), 1.0),
            text=f"{atom} {ss.mastery.mean(atom):.0%}",
        )
    if ERRORS:
        st.sidebar.error("Ошибки в контенте: " + "; ".join(ERRORS[:5]))


def submit(stdout: str = "", answer: int | None = None) -> None:
    ss = st.session_state
    task = ss.task
    ss.attempts += 1
    ok, message = check(ss.sandbox, task, stdout, answer)
    ss.result = (ok, message)

    # only the first attempt counts towards mastery
    if ss.attempts == 1:
        ss.mastery.update(task["primary_atom"], ok, ss.hints)
        write_row(
            session=ss.session,
            task_id=task["id"],
            atom=task["primary_atom"],
            difficulty=task.get("difficulty", 0),
            correct=ok,
            hints_used=ss.hints,
            attempts=ss.attempts,
            seconds=round(time.time() - ss.started),
            check_message=message,
        )


def render_task() -> None:
    ss = st.session_state
    task = ss.task
    if task is None:
        st.success("Все навыки модуля освоены. Молодец!")
        return

    st.caption(f"навык {task['primary_atom']} · сложность {task.get('difficulty', 0):+.1f}")
    st.subheader(task["prompt"])

    if task["type"] == "mcq":
        answer = st.radio("Вариант", task["options"], index=None, key=f"mcq-{task['id']}")
        if st.button("Проверить", type="primary", disabled=answer is None):
            submit(answer=task["options"].index(answer))
    else:
        command = st.text_input("Команда", key=f"cmd-{task['id']}", placeholder="cd docs")
        col1, col2 = st.columns(2)
        if col1.button("Выполнить", use_container_width=True, disabled=not command):
            result = ss.sandbox.run(command)
            ss.output = (result["stdout"] + result["stderr"]).strip()
        if col2.button("Проверить", type="primary", use_container_width=True, disabled=not command):
            result = ss.sandbox.run(command)
            ss.output = (result["stdout"] + result["stderr"]).strip()
            submit(stdout=result["stdout"])

    if ss.output:
        st.code(ss.output)

    if ss.result:
        ok, message = ss.result
        if ok:
            st.success(message)
            st.info(task.get("explanation", ""))
            if st.button("Следующая задача", type="primary"):
                load_next()
                st.rerun()
        else:
            st.error(message)

    with st.expander(f"Подсказка ({ss.hints} из 3)"):
        for hint in task["hints"][: ss.hints]:
            st.write(hint)
        if ss.hints < min(3, len(task["hints"])):
            if st.button("Показать подсказку"):
                ss.hints += 1
                st.rerun()


init_state()
sidebar()
render_task()
