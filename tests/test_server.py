from __future__ import annotations

import asyncio
import json

import pytest

from server import Room, handle, load_settings, valid_nick


def settings(**over):
    base = dict(load_settings())
    base.update(over)
    return base


def test_nick_rules():
    assert valid_nick("masha")
    assert valid_nick("a-1_b")
    assert not valid_nick("a")
    assert not valid_nick("teacher")
    assert not valid_nick("Маша")
    assert not valid_nick("a" * 17)
    assert not valid_nick("a b")


def test_room_resumes_the_same_session():
    room = Room(settings())
    first = room.join("masha")
    first.seen.add("nav_001")
    second = room.join("masha")
    assert first is second
    assert "nav_001" in second.seen
    first.close()


def test_room_refuses_extra_students():
    room = Room(settings(max_students=1))
    assert room.join("masha") is not None
    assert room.join("petya") is None
    room.sessions["masha"].close()


async def collect(room, messages):
    reader = asyncio.StreamReader()
    reader.feed_data("".join(json.dumps(m) + "\n" for m in messages).encode("utf-8"))
    reader.feed_eof()
    writer = FakeWriter()
    await handle(room, reader, writer)
    return [json.loads(line) for line in writer.lines]


class FakeWriter:
    def __init__(self):
        self.lines = []
        self.closed = False

    def write(self, data):
        self.lines.extend(data.decode("utf-8").splitlines())

    async def drain(self):
        pass

    def close(self):
        self.closed = True


def test_server_answers_login_with_a_task():
    room = Room(settings())
    try:
        replies = asyncio.run(collect(room, [{"type": "login", "nick": "masha"}]))
        assert replies[0]["type"] == "text"
        assert "задание" in replies[0]["text"]
    finally:
        for session in room.sessions.values():
            session.close()


def test_server_rejects_wrong_teacher_password():
    room = Room(settings(teacher_password="secret"))
    replies = asyncio.run(collect(room, [{"type": "teacher", "password": "nope"}]))
    assert replies[0]["type"] == "error"


def test_duplicate_online_nick_does_not_disconnect_current_student():
    room = Room(settings())
    room.online.add('masha')
    replies = asyncio.run(collect(room, [{'type': 'login', 'nick': 'masha'}]))
    assert replies[0]['type'] == 'error'
    assert 'masha' in room.online
