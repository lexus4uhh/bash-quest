from __future__ import annotations

import sys

from engine.ansi import Palette, supports_color
from engine.session import Session

try:
    from prompt_toolkit import PromptSession
except ImportError:
    PromptSession = None

READER = (
    PromptSession(enable_history_search=True)
    if PromptSession and sys.stdin.isatty()
    else None
)


def ask(prompt: str) -> str:
    try:
        return READER.prompt(prompt) if READER else input(prompt)
    except (EOFError, KeyboardInterrupt):
        print()
        return "/quit"


def main() -> int:
    s = Session()
    s.colour = Palette(supports_color())

    errors = s.content_errors()
    if errors:
        print("ошибки в контенте:")
        for error in errors:
            print(" -", error)
        s.close()
        return 1

    print(f"{s.paint('bold', 'Bash-Quest')} {s.paint('grey', 'модуль «Навигация и файлы»')}")

    try:
        print(s.next_task())
        while s.task is not None:
            text = s.submit(ask(s.prompt()).strip())
            if text == "__quit__":
                break
            if text:
                print(text)
            if s.passed:
                input(s.paint("grey", "Enter — следующее задание"))
                print(s.next_task())
    except KeyboardInterrupt:
        print()
    finally:
        s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
