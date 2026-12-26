"""Configuration and nickname rules for the web classroom."""
from __future__ import annotations

import tomllib

from engine.config import BASE_DIR

SETTINGS = BASE_DIR / "server.toml"
DEFAULTS = {
    "teacher_password": "teacher",
    "max_students": 25,
    "idle_minutes": 15,
    "web_host": "127.0.0.1",
    "web_port": 8080,
}
NICK_CHARS = set("abcdefghijklmnopqrstuvwxyz0123456789-_")


def load_settings() -> dict:
    settings = dict(DEFAULTS)
    if SETTINGS.exists():
        with SETTINGS.open("rb") as file:
            settings.update(tomllib.load(file))
    return settings


def valid_nick(nick: str) -> bool:
    return 2 <= len(nick) <= 16 and set(nick) <= NICK_CHARS and nick != "teacher"
