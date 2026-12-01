from __future__ import annotations

import argparse
import getpass
import json
import socket

from engine.ansi import Palette, supports_color
from engine.console import ask, make_reader

READER = None


def read_line(prompt: str) -> str:
    """reads one line, with editable history when the console allows it."""
    return ask(READER, prompt)


class Link:
    """One socket to the server: json lines in, json lines out."""

    def __init__(self, host: str, port: int) -> None:
        self.sock = socket.create_connection((host, port), timeout=10)
        self.sock.settimeout(None)
        self.buffer = b""

    def send(self, **payload) -> None:
        self.sock.sendall((json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))

    def recv(self) -> dict | None:
        while b"\n" not in self.buffer:
            chunk = self.sock.recv(4096)
            if not chunk:
                return None
            self.buffer += chunk
        line, _, self.buffer = self.buffer.partition(b"\n")
        return json.loads(line.decode("utf-8"))

    def close(self) -> None:
        self.sock.close()


def run_student(host: str, port: int) -> int:
    paint = Palette(supports_color())
    nick = ""
    while not nick:
        try:
            nick = input("твой ник: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return 0

    link = Link(host, port)
    link.send(type="login", nick=nick, colour=supports_color())

    while True:
        message = link.recv()
        if message is None:
            print(paint.red("связь потеряна, зайди снова с тем же ником"))
            return 1

        kind = message.get("type")
        if kind == "error":
            print(paint.red(message["text"]))
            return 1
        if kind == "bye":
            print(message["text"])
            return 0
        if kind == "text":
            print(message["text"])
            continue
        if kind == "enter":
            read_line(paint.grey(message["text"]))
            link.send(type="line", text="")
            continue
        if kind == "prompt":
            line = read_line(message["text"])
            link.send(type="line", text=line)
            continue


def run_teacher(host: str, port: int) -> int:
    paint = Palette(supports_color())
    link = Link(host, port)
    link.send(type="teacher", password=getpass.getpass("пароль учителя: "))

    first = link.recv()
    if first is None or first.get("type") == "error":
        print(paint.red((first or {}).get("text", "нет связи")))
        return 1

    try:
        while True:
            board = link.recv()
            if board is None:
                print("связь потеряна")
                return 1
            if board.get("type") != "board":
                continue
            print(paint.clear(), end="")
            print(paint.bold("Bash-Quest — учитель") + "\n")
            print(f"{'ник':<12}{'задание':<10}{'навык':<9}{'решено':>7}{'поп':>5}{'под':>5}  ввод")
            for row in board["rows"]:
                mark = "" if row["online"] else paint.grey(" ~")
                print(
                    f"{row['nick']:<12}{row['task']:<10}{row['atom']:<9}"
                    f"{row['solved']:>7}{row['attempts']:>5}{row['hints']:>5}  "
                    f"{row['last'][:28]}{mark}"
                )
            if not board["rows"]:
                print(paint.grey("пока никто не зашёл"))
            print(paint.grey("\nCtrl+C — выйти, ~ — нет на связи"))
    except KeyboardInterrupt:
        return 0
    finally:
        link.close()


def main() -> int:
    global READER

    parser = argparse.ArgumentParser(description="bash-quest client")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--teacher", action="store_true")
    args = parser.parse_args()

    READER = make_reader()

    try:
        if args.teacher:
            return run_teacher(args.host, args.port)
        return run_student(args.host, args.port)
    except OSError as error:
        print(f"не удалось подключиться: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
