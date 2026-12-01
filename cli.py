from __future__ import annotations

import os
import sys
import textwrap
import time

from engine.checker import check
from engine.content import load_content, resolve_world
from engine.log import new_session, write_row
from engine.mastery import Mastery
from engine.sandbox import Sandbox
from engine.selector import next_task
from engine.validate import validate

try:
    from prompt_toolkit import PromptSession
except ImportError:
    PromptSession = None

ATOMS, WORLDS, TASKS = load_content()
WIDTH = 74

if os.name == "nt":
    os.system("")  # turns on ansi support in the windows console

COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
GREEN, RED, GREY, CYAN, BOLD, OFF = (
    ("\x1b[32m", "\x1b[31m", "\x1b[90m", "\x1b[36m", "\x1b[1m", "\x1b[0m")
    if COLOR
    else ("",) * 6
)

ACTIONS = {
    "/check": "проверить ответ",
    "/hint": "подсказка",
    "/next": "следующее задание",
    "/quit": "выйти",
}

READER = (
    PromptSession(enable_history_search=True)
    if PromptSession and sys.stdin.isatty()
    else None
)


def wrap(text: str, indent: str = "") -> str:
    return textwrap.fill(text, WIDTH, initial_indent=indent, subsequent_indent=indent)


class Session:
    """One run of the trainer: sandbox, task, hints and skill estimates."""

    def __init__(self) -> None:
        self.id = new_session()
        self.mastery = Mastery(ATOMS)
        self.seen: set[str] = set()
        self.sandbox = Sandbox()
        self.task: dict | None = None
        self.stdout = ""
        self.answer: int | None = None
        self.hints = 0
        self.attempts = 0
        self.started = time.time()

    def close(self) -> None:
        self.sandbox.close()

    def path(self) -> str:
        cwd = self.sandbox.cwd
        return "~" if not cwd else f"~/{cwd}"

    def prompt(self) -> str:
        return f"{GREEN}{BOLD}student@bash{OFF}:{CYAN}{self.path()}{OFF}$ "

    def load_next(self) -> None:
        self.task = next_task(TASKS, self.mastery, self.seen)
        self.answer = None
        self.hints = 0
        self.attempts = 0
        self.stdout = ""
        self.started = time.time()
        if self.task is None:
            return
        self.seen.add(self.task["id"])
        world = resolve_world(self.task, WORLDS)
        self.sandbox.prepare(world["tree"], world["cwd"])
        self.show_task()

    def show_task(self) -> None:
        task = self.task
        atom = ATOMS[task["primary_atom"]]
        print()
        print(GREY + "-" * WIDTH + OFF)
        print(
            f"{BOLD}задание {len(self.seen)} из {len(TASKS)}{OFF}  "
            f"{GREY}{task['primary_atom']} · {atom['title']}{OFF}"
        )
        print()
        if task.get("context"):
            print(wrap(task["context"]))
            print()
        print(wrap(task["prompt"]))

        rows = [("дано", task["given"])] if task.get("given") else []
        if task.get("goal"):
            rows.append(("цель", task["goal"]))
        for item in task.get("accepts", []):
            rows.append(("зачёт", item))
        for item in task.get("constraints", []):
            rows.append(("условие", item))
        if rows:
            print()
            for key, value in rows:
                lines = textwrap.wrap(value, WIDTH - 9)
                print(f"{GREY}{key:<8}{OFF}{lines[0]}")
                for line in lines[1:]:
                    print(" " * 8 + line)

        if task["type"] == "mcq":
            print()
            for index, option in enumerate(task["options"], start=1):
                print(f"  {index}) {option}")

        print()
        print(GREY + "  ".join(f"{name} {note}" for name, note in ACTIONS.items()) + OFF)
        print(GREY + "-" * WIDTH + OFF)

    def run(self, line: str) -> None:
        result = self.sandbox.run(line)
        self.stdout = result["stdout"]
        if result["stdout"]:
            print(result["stdout"])
        if result["stderr"]:
            print(f"{RED}{result['stderr'].rstrip()}{OFF}")
        if result["exit_code"] == 0 and check(self.sandbox, self.task, self.stdout)[0]:
            print(f"{GREY}похоже, готово. набери /check{OFF}")

    def hint(self) -> None:
        limit = min(3, len(self.task["hints"]))
        if self.hints >= limit:
            print(f"{GREY}подсказки кончились{OFF}")
            return
        print(f"{GREY}{self.hints + 1}/{limit}{OFF} {self.task['hints'][self.hints]}")
        self.hints += 1

    def check(self) -> bool:
        """checks the task, reports the verdict, returns whether it is solved."""
        task = self.task
        if task["type"] == "mcq" and self.answer is None:
            print("сначала выбери вариант: введи его номер")
            return False

        self.attempts += 1
        ok, message = check(self.sandbox, task, self.stdout, self.answer)

        # only the first attempt counts towards mastery
        if self.attempts == 1:
            self.mastery.update(task["primary_atom"], ok, self.hints)
            write_row(
                session=self.id,
                task_id=task["id"],
                atom=task["primary_atom"],
                difficulty=task.get("difficulty", 0),
                correct=ok,
                hints_used=self.hints,
                attempts=self.attempts,
                seconds=round(time.time() - self.started),
                check_message=message,
            )

        print(f"{GREEN if ok else RED}{message}{OFF}")
        if ok and task.get("explanation"):
            print(wrap(task["explanation"]))
        return ok


def ask(s: Session) -> str:
    try:
        return READER.prompt(s.prompt()) if READER else input(s.prompt())
    except (EOFError, KeyboardInterrupt):
        print()
        return "/quit"


def main() -> int:
    errors = validate(ATOMS, WORLDS, TASKS)
    if errors:
        print("ошибки в контенте:")
        for error in errors:
            print(" -", error)
        return 1

    s = Session()
    print(f"{BOLD}Bash-Quest{OFF} {GREY}модуль «Навигация и файлы»{OFF}")

    try:
        s.load_next()
        while s.task is not None:
            line = ask(s).strip()
            if not line:
                continue
            if line in ("/quit", "/exit", "/q"):
                break
            if line == "/hint":
                s.hint()
            elif line == "/next":
                s.load_next()
            elif line == "/check":
                if s.check():
                    input(f"{GREY}Enter — следующее задание{OFF}")
                    s.load_next()
            elif s.task["type"] == "mcq" and line.isdigit():
                index = int(line) - 1
                if 0 <= index < len(s.task["options"]):
                    s.answer = index
                    print(f"{GREY}выбран вариант {line}: {s.task['options'][index]}{OFF}")
                else:
                    print(f"нет варианта {line}")
            else:
                s.run(line)

        if s.task is None:
            print(f"\n{GREEN}все навыки модуля освоены. готово.{OFF}")
    except KeyboardInterrupt:
        print()
    finally:
        s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
