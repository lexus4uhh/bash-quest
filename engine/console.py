from __future__ import annotations

import sys


def make_reader():
    """line reader with history, or none when there is no real console."""
    if not sys.stdin.isatty():
        return None
    try:
        from prompt_toolkit import PromptSession

        return PromptSession(enable_history_search=True)
    except Exception:
        return None


def ask(reader, prompt: str) -> str:
    """reads one line, falling back to plain input on any console problem."""
    if reader is not None:
        try:
            return reader.prompt(prompt)
        except (EOFError, KeyboardInterrupt):
            print()
            return "/quit"
        except Exception:
            pass
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        print()
        return "/quit"
