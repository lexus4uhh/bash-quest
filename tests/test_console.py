from __future__ import annotations

import pytest

from engine.console import ask


def test_ask_falls_back_when_the_reader_is_missing(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: "/hint")
    assert ask(None, "> ") == "/hint"


def test_ask_treats_ctrl_c_as_quit(monkeypatch):
    def boom(prompt):
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", boom)
    assert ask(None, "> ") == "/quit"


class BrokenReader:
    def prompt(self, prompt):
        raise RuntimeError("no console")


def test_ask_survives_a_broken_reader(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: "pwd")
    assert ask(BrokenReader(), "> ") == "pwd"
