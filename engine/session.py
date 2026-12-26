from __future__ import annotations

import textwrap
import time

from engine.ansi import Palette
from engine.checker import check
from engine.content import load_content, resolve_world
from engine.log import new_session, write_row
from engine.mastery import Mastery
from engine.sandbox import Sandbox
from engine.selector import explain_choice, next_task

ATOMS, WORLDS, TASKS = load_content()

WIDTH = 74
ACTIONS = {
    "/check": "проверить ответ",
    "/hint": "подсказка",
    "/next": "следующее задание",
    "/quit": "выйти",
}


class Session:
    """One student run: sandbox, task, hints and skill estimates.

    Public methods return text for the browser to display.
    """

    def __init__(self, nick: str = "") -> None:
        self.nick = nick
        self.id = new_session()
        self.mastery = Mastery(ATOMS, TASKS)
        self.reason = ""
        self.seen: set[str] = set()
        self.sandbox = Sandbox()
        self.task: dict | None = None
        self.pending_task: dict | None = None
        self.colour = Palette(False)
        self.stdout = ""
        self.answer: int | None = None
        self.hints = 0
        self.answer_shown = False
        self.attempts = 0
        self.started = time.time()
        self.solved = 0
        self.passed = False

    # ---------- lifecycle ----------

    def close(self) -> None:
        self.sandbox.close()

    # ---------- rendering helpers ----------

    def paint(self, method: str, text: str) -> str:
        return getattr(self.colour, method)(text)

    def path(self) -> str:
        cwd = self.sandbox.cwd
        return "~" if not cwd else f"~/{cwd}"

    def prompt(self) -> str:
        return (
            f"{self.paint('green', 'student@bash')}"
            f":{self.paint('cyan', self.path())}$ "
        )

    def wrap(self, text: str, indent: str = "") -> str:
        return textwrap.fill(
            text, WIDTH, initial_indent=indent, subsequent_indent=indent
        )

    # ---------- task flow ----------

    def paid_hints(self) -> int:
        """hints that cost mastery: a help pointer is always free."""
        if self.answer_shown:
            return 3
        free = 1 if self.task and self.task.get("help_hint") else 0
        return max(0, self.hints - free)

    def next_task(self) -> str:
        task = self.pending_task or next_task(TASKS, self.mastery, self.seen)
        if task and self.pending_task is None:
            self.reason = explain_choice(task, self.task, self.mastery, self.seen, TASKS)
        # A failed preparation may have partially cleared the previous world.
        # Keep the new task pending so the same task can be prepared again.
        self.task = None
        self.pending_task = task
        if task is not None:
            world = resolve_world(task, WORLDS)
            self.sandbox.prepare(world["tree"], world["cwd"])
        self.task = task
        self.pending_task = None
        self.answer = None
        self.hints = 0
        self.answer_shown = False
        self.attempts = 0
        self.stdout = ""
        self.passed = False
        self.started = time.time()
        if self.task is None:
            if all(self.mastery.mastered(atom) for atom in ATOMS):
                return self.paint("green", "Все навыки освоены. Тренировка завершена!")
            return self.paint("green", "доступные задания закончились. Для оценки навыков может потребоваться больше практики.")

        self.seen.add(self.task["id"])
        return self.task_text()

    def task_text(self) -> str:
        task = self.task
        if task is None:
            return self.paint("green", "доступные задания закончились.")
        atom = ATOMS[task["primary_atom"]]
        out = ["", self.paint("grey", "-" * WIDTH)]
        out.append(
            f"{self.paint('bold', f'задание {len(self.seen)} из {len(TASKS)}')}  "
            f"{self.paint('grey', task['primary_atom'] + ' · ' + atom['title'])}"
        )
        out.append("")
        out.append(self.paint("cyan", self.wrap("Почему эта задача? " + self.reason)))
        out.append("")
        if task.get("context"):
            out += [self.wrap(task["context"]), ""]
        out.append(self.wrap(task["prompt"]))

        rows = [("дано", task["given"])] if task.get("given") else []
        if task.get("goal"):
            rows.append(("цель", task["goal"]))
        for item in task.get("accepts", []):
            rows.append(("зачёт", item))
        for item in task.get("constraints", []):
            rows.append(("условие", item))
        if rows:
            out.append("")
            for key, value in rows:
                lines = self._wrap_rows(value)
                out.append(f"{self.paint('grey', f'{key:<8}')}{lines[0]}")
                out += [" " * 8 + line for line in lines[1:]]

        if task["type"] == "mcq":
            out.append("")
            out += [
                f"  {index}) {option}"
                for index, option in enumerate(task["options"], start=1)
            ]

        out.append("")
        out.append(
            self.paint("grey", "  ".join(f"{name} {note}" for name, note in ACTIONS.items()))
        )
        out.append(self.paint("grey", "-" * WIDTH))
        return "\n".join(out)

    def _wrap_rows(self, value: str) -> list[str]:
        return textwrap.wrap(value, WIDTH - 9) or [""]

    # ---------- input actions ----------

    def submit(self, line: str) -> str:
        """handles one line of student input and returns what to print."""
        self.passed = False

        if not line:
            return ""
        if line in ("/quit", "/exit", "/q"):
            return "__quit__"
        if self.task is None:
            return "доступные задания закончились. Введи /quit, чтобы выйти."
        if line == "/hint":
            return self.hint()
        if line == "/next":
            write_row(
                nickname=self.nick, session=self.id, task_id=self.task["id"],
                atom=self.task["primary_atom"], difficulty=self.task.get("difficulty", 0),
                correct="", hints_used=self.paid_hints(), attempts=self.attempts,
                seconds=round(time.time() - self.started), check_message="skipped",
            )
            return self.next_task()
        if line == "/check":
            return self.verdict()
        if self.task["type"] == "mcq" and line.isdigit():
            return self.pick(line)
        return self.run(line)

    def run(self, line: str) -> str:
        result = self.sandbox.run(line)
        self.stdout = result["stdout"]
        out = []
        if result["stdout"]:
            out.append(result["stdout"])
        if result["stderr"]:
            out.append(self.paint("red", result["stderr"].rstrip()))
        if result["exit_code"] == 0 and check(self.sandbox, self.task, self.stdout)[0]:
            out.append(self.paint("grey", "похоже, готово. набери /check"))
        return "\n".join(out)

    def pick(self, line: str) -> str:
        index = int(line) - 1
        options = self.task["options"]
        if not 0 <= index < len(options):
            return f"нет варианта {line}"
        self.answer = index
        return self.paint("grey", f"выбран вариант {line}: {options[index]}")

    def hint(self) -> str:
        limit = min(3, len(self.task["hints"]))
        if self.hints >= limit:
            return self.paint("grey", "подсказки кончились")
        text = self.task["hints"][self.hints]
        self.hints += 1
        if text.startswith("Введи:") or self.hints >= len(self.task["hints"]):
            self.answer_shown = True
        return f"{self.paint('grey', f'{self.hints}/{limit}')} {text}"

    def verdict(self) -> str:
        task = self.task
        if task["type"] == "mcq" and self.answer is None:
            return "сначала выбери вариант: введи его номер"

        self.attempts += 1
        ok, message = check(self.sandbox, task, self.stdout, self.answer)

        # Only the first attempt counts towards mastery; log retries as well.
        if self.attempts == 1:
            self.mastery.record_first_check(task, ok, self.paid_hints())
        write_row(
            nickname=self.nick,
            session=self.id,
            task_id=task["id"],
            atom=task["primary_atom"],
            difficulty=task.get("difficulty", 0),
            correct=ok,
            hints_used=self.paid_hints(),
            attempts=self.attempts,
            seconds=round(time.time() - self.started),
            check_message=message,
        )

        out = [self.paint("green", message) if ok else self.paint("red", message)]
        self.passed = ok
        if ok:
            self.solved += 1
            atom = task["primary_atom"]
            if self.attempts > 1:
                out.append("Ошибка исправлена. Для зачёта навыка нужна первая попытка.")
            elif self.paid_hints():
                out.append("Решено с помощью. Для зачёта навыка попробуй без подсказок.")
            elif self.mastery.mastered(atom):
                out.append(self.paint("green", f"Решаю самостоятельно · {ATOMS[atom]['title']}"))
            elif self.mastery.independent[atom] & self.mastery.qualifying[atom]:
                out.append("Для статуса «Решаю самостоятельно» реши ещё одну задачу по теме")
                out.append("с первой попытки без подсказок.")
            else:
                out.append(self.wrap("Для статуса «Решаю самостоятельно» нужна ещё одна задача по теме "
                                     "средней сложности или выше с первой попытки без подсказок."))
            if task.get("explanation"):
                out.append(self.wrap(task["explanation"]))
        return "\n".join(out)
