from __future__ import annotations

import asyncio
import json
import time
import tomllib

from engine.ansi import Palette
from engine.config import BASE_DIR
from engine.session import Session

SETTINGS = BASE_DIR / "server.toml"
DEFAULTS = {
    "port": 8765,
    "teacher_password": "teacher",
    "max_students": 25,
    "idle_minutes": 15,
}
NICK_CHARS = set("abcdefghijklmnopqrstuvwxyz0123456789-_")


def load_settings() -> dict:
    settings = dict(DEFAULTS)
    if SETTINGS.exists():
        with open(SETTINGS, "rb") as f:
            settings.update(tomllib.load(f))
    return settings


def valid_nick(nick: str) -> bool:
    return 2 <= len(nick) <= 16 and set(nick) <= NICK_CHARS and nick != "teacher"


async def read_message(reader: asyncio.StreamReader) -> dict | None:
    line = await reader.readline()
    if not line:
        return None
    try:
        return json.loads(line.decode("utf-8"))
    except json.JSONDecodeError:
        return {}


async def send(writer: asyncio.StreamWriter, **payload) -> None:
    writer.write((json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))
    await writer.drain()


class Room:
    """Every live student session plus the sockets watching the board."""

    def __init__(self, settings: dict) -> None:
        self.settings = settings
        self.sessions: dict[str, Session] = {}
        self.online: set[str] = set()
        self.watchers: set[asyncio.StreamWriter] = set()

    def join(self, nick: str) -> Session | None:
        """resume a live session, or create one. none means the room is full."""
        session = self.sessions.get(nick)
        if session is not None:
            session.idle_since = None
            return session
        if len(self.sessions) >= self.settings["max_students"]:
            return None
        session = Session(nick)
        self.sessions[nick] = session
        return session

    def leave(self, nick: str) -> None:
        session = self.sessions.get(nick)
        if session is not None:
            session.idle_since = time.monotonic()

    def prune(self) -> None:
        """drops sessions idle for too long, their progress goes with them."""
        limit = self.settings["idle_minutes"] * 60
        now = time.monotonic()
        for nick, session in list(self.sessions.items()):
            if session.idle_since is not None and now - session.idle_since > limit:
                session.close()
                del self.sessions[nick]

    def snapshot(self) -> list[dict]:
        rows = []
        for nick, session in sorted(self.sessions.items()):
            task = session.task
            rows.append(
                {
                    "nick": nick,
                    "task": task["id"] if task else "-",
                    "atom": task["primary_atom"] if task else "-",
                    "solved": session.solved,
                    "attempts": session.attempts,
                    "hints": session.hints,
                    "last": session.last_input,
                    "online": nick in self.online,
                }
            )
        return rows

    async def broadcast(self) -> None:
        if not self.watchers:
            return
        payload = json.dumps({"type": "board", "rows": self.snapshot()}) + "\n"
        for writer in list(self.watchers):
            try:
                writer.write(payload.encode("utf-8"))
                await writer.drain()
            except (ConnectionError, RuntimeError):
                self.watchers.discard(writer)


async def serve_student(room: Room, reader, writer, nick: str, colour: bool) -> None:
    if nick in room.online:
        await send(writer, type="error", text="этот ник уже подключён")
        return
    session = room.join(nick)
    if session is None:
        await send(writer, type="error", text="мест нет, попробуй позже")
        return

    # the client knows its own console, so colours are painted here on request
    session.colour = Palette(colour)

    room.online.add(nick)
    # a fresh session shows its task, a resumed one repeats the current task
    try:
        initial = (await asyncio.to_thread(session.next_task)
                   if session.pending_task or not session.seen else session.task_text())
        await send(writer, type="text", text=initial)

        while True:
            await send(writer, type="prompt", text=session.prompt())
            message = await read_message(reader)
            if message is None:
                break

            text = await asyncio.to_thread(session.submit, (message.get("text") or "").strip())
            if text == "__quit__":
                await send(writer, type="bye", text="до встречи")
                break
            if text:
                await send(writer, type="text", text=text)

            if session.passed:
                await send(writer, type="enter", text="Enter — следующее задание")
                if await read_message(reader) is None:
                    break
                await send(writer, type="text", text=await asyncio.to_thread(session.next_task))
    finally:
        room.online.discard(nick)
        room.leave(nick)


async def serve_teacher(room: Room, reader, writer) -> None:
    await send(writer, type="ok", text="режим учителя")
    room.watchers.add(writer)
    try:
        while await read_message(reader) is not None:
            pass
    finally:
        room.watchers.discard(writer)


async def handle(room: Room, reader, writer) -> None:
    hello = await read_message(reader)
    kind = (hello or {}).get("type")
    nick = ""

    try:
        if kind == "teacher":
            if hello.get("password") != room.settings["teacher_password"]:
                await send(writer, type="error", text="неверный пароль")
                return
            await serve_teacher(room, reader, writer)
        elif kind == "login":
            nick = hello.get("nick", "")
            if not isinstance(nick, str) or not valid_nick(nick):
                await send(writer, type="error", text="ник: 2-16 символов, латиница, цифры, - и _")
                return
            await serve_student(room, reader, writer, nick, hello.get("colour", True))
        else:
            await send(writer, type="error", text="первое сообщение должно быть login или teacher")
    except (ConnectionError, asyncio.IncompleteReadError):
        pass
    finally:
        writer.close()


async def ticker(room: Room) -> None:
    while True:
        await asyncio.sleep(1)
        room.prune()
        await room.broadcast()


async def main() -> None:
    settings = load_settings()
    if not settings.get("teacher_password") or settings["teacher_password"] in {"teacher", "смени-меня"}:
        raise SystemExit("Укажите собственный teacher_password в server.toml.")
    room = Room(settings)
    ticker_task = asyncio.create_task(ticker(room))
    server = await asyncio.start_server(
        lambda r, w: handle(room, r, w), "0.0.0.0", settings["port"]
    )
    print(f"порт {settings['port']}, учеников максимум {settings['max_students']}")
    try:
        async with server:
            await server.serve_forever()
    finally:
        ticker_task.cancel()
        await asyncio.gather(ticker_task, return_exceptions=True)
        for session in room.sessions.values():
            await asyncio.to_thread(session.close)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print()
