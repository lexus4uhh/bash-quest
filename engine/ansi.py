from __future__ import annotations

import ctypes
import os
import sys

ENABLE_VT = 0x0004
STD_OUTPUT_HANDLE = -11


def enable_virtual_terminal() -> bool:
    """windows consoles ignore ansi until the vt flag is set."""
    if os.name != "nt":
        return True
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.GetStdHandle(STD_OUTPUT_HANDLE)
    mode = ctypes.c_uint32()
    if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        return False
    return bool(kernel32.SetConsoleMode(handle, mode.value | ENABLE_VT))


def supports_color() -> bool:
    if os.environ.get("NO_COLOR") or not sys.stdout.isatty():
        return False
    return enable_virtual_terminal()


class Palette:
    """ansi codes when colour is allowed, empty strings otherwise."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _paint(self, code: str, text: str) -> str:
        return f"\x1b[{code}m{text}\x1b[0m" if self.enabled else text

    def green(self, text: str) -> str:
        return self._paint("32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)

    def grey(self, text: str) -> str:
        return self._paint("90", text)

    def cyan(self, text: str) -> str:
        return self._paint("36", text)

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def clear(self) -> str:
        return "\x1b[2J\x1b[H" if self.enabled else ""
