"""Browser interface for Bash-Quest; one line-based Docker session per student."""
from __future__ import annotations

import hmac
import json
import logging
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from engine.ansi import Palette
from engine.log import delete_nickname
from engine.session import Session
from engine.settings import load_settings, valid_nick

WEB = Path(__file__).resolve().parent / "web"
MAX_BODY = 16384
logger = logging.getLogger(__name__)


class ClassroomHTTPServer(ThreadingHTTPServer):
    # Allow simultaneous browser connections at the start of a lesson.
    request_queue_size = 128


class WebRoom:
    def __init__(self, settings, session_factory=Session):
        self.settings = settings
        self.session_factory = session_factory
        self.students = {}
        self.teacher_tokens = set()
        self.lock = threading.RLock()

    def login(self, nick, token=""):
        if not isinstance(nick, str) or not valid_nick(nick):
            return 400, {"error": "Ник: 2–16 латинских букв, цифр, - или _."}
        with self.lock:
            entry = self.students.get(nick)
            if entry:
                if not isinstance(token, str) or not token or not hmac.compare_digest(token.encode(), entry["token"].encode()):
                    return 403, {"error": "Этот ник занят. Используйте секрет восстановления."}
                entry["seen"] = time.monotonic()
                return 200, {"token": entry["token"]}
            if len(self.students) >= self.settings["max_students"]:
                return 409, {"error": "Мест больше нет."}
            entry = {"token": secrets.token_urlsafe(32), "session": self.session_factory(nick),
                     "lock": threading.Lock(), "seen": time.monotonic(), "next": False}
            entry["session"].colour = Palette(True)
            self.students[nick] = entry
            return 200, {"token": entry["token"]}

    def find(self, nick, token):
        if not isinstance(nick, str):
            return None
        with self.lock:
            entry = self.students.get(nick)
            if not entry or not isinstance(token, str) or not hmac.compare_digest(token.encode(), entry["token"].encode()):
                return None
            entry["seen"] = time.monotonic()
            return entry

    def student(self, nick, token, action, line=""):
        entry = self.find(nick, token)
        if entry is None:
            return 403, {"error": "Сессия не найдена или секрет неверен."}
        if not isinstance(line, str) or len(line) > 4096:
            return 400, {"error": "Слишком длинная команда."}
        with entry["lock"]:
            with self.lock:
                if self.students.get(nick) is not entry:
                    return 403, {"error": "Сессия больше недоступна."}
            session = entry["session"]
            try:
                if action == "heartbeat":
                    return 200, {"ok": True}
                if action == "open":
                    if session.pending_task or not session.seen:
                        text = session.next_task()
                        entry["next"] = False
                    else:
                        text = session.task_text()
                elif action == "line":
                    if entry["next"] or session.pending_task:
                        text = session.next_task()
                        entry["next"] = False
                    else:
                        text = session.submit(line.strip())
                        entry["next"] = session.passed
                else:
                    return 400, {"error": "Неизвестное действие."}
                if text == "__quit__":
                    return 200, {"text": "До встречи!", "quit": True}
                return 200, {"text": text, "prompt": session.prompt(),
                             "next": entry["next"], "finished": session.task is None}
            except Exception:
                logger.exception("Student session operation failed (action=%s)", action)
                if session.pending_task:
                    return 500, {"error": "Не удалось подготовить задание. Повторите ввод или обратитесь к учителю."}
                return 500, {"error": "Ошибка подготовки или выполнения задания. Обратитесь к учителю."}

    def teacher_login(self, password):
        expected = self.settings.get("teacher_password", "")
        if not isinstance(password, str) or not isinstance(expected, str) or not expected or not hmac.compare_digest(password.encode(), expected.encode()):
            return 403, {"error": "Неверный пароль."}
        token = secrets.token_urlsafe(32)
        with self.lock:
            self.teacher_tokens.add(token)
        return 200, {"token": token}

    def board(self, token):
        with self.lock:
            if not isinstance(token, str) or token not in self.teacher_tokens:
                return 403, {"error": "Требуется вход учителя."}
            entries = list(self.students.items())
        rows = []
        for nick, entry in sorted(entries):
            with entry["lock"]:
                session = entry["session"]
                rows.append({"nick": nick, "task": session.task["id"] if session.task else "—",
                             "atom": session.task["primary_atom"] if session.task else "—",
                             "solved": session.solved, "attempts": session.attempts,
                             "hints": session.hints,
                             "online": time.monotonic() - entry["seen"] < 30})
        return 200, {"rows": rows}

    def manage_student(self, token, nick, action):
        if not isinstance(nick, str) or not valid_nick(nick) or action not in ("end", "delete"):
            return 400, {"error": "Некорректный ник или действие."}
        with self.lock:
            if not isinstance(token, str) or token not in self.teacher_tokens:
                return 403, {"error": "Требуется вход учителя."}
            entry = self.students.get(nick)

        # A detached entry is checked again after acquiring its lock; this also
        # serializes deletion with commands and prevents post-deletion writes.
        lock = entry["lock"] if entry else threading.Lock()
        with lock, self.lock:
            if self.students.get(nick) is not entry:
                return 409, {"error": "Сессия изменилась. Обновите список и повторите."}
            if action == "end" and entry is None:
                return 404, {"error": "Сессия не найдена."}
            try:
                if entry is not None:
                    del self.students[nick]
                    entry["session"].close()
                deleted = delete_nickname(nick) if action == "delete" else 0
            except Exception:
                logger.exception("Teacher student management operation failed")
                return 500, {"error": "Не удалось завершить действие. Проверьте журнал сервера."}
            return 200, {"ended": entry is not None, "deleted_rows": deleted}

    def prune(self):
        cutoff = time.monotonic() - self.settings["idle_minutes"] * 60
        with self.lock:
            stale = [(nick, entry) for nick, entry in self.students.items() if entry["seen"] < cutoff]
            for nick, entry in stale:
                if entry["lock"].acquire(blocking=False):
                    try:
                        if entry["seen"] < cutoff:
                            del self.students[nick]
                            entry["session"].close()
                    finally:
                        entry["lock"].release()

    def close(self):
        with self.lock:
            entries = list(self.students.values())
            self.students.clear()
        for entry in entries:
            with entry["lock"]:
                entry["session"].close()


def make_handler(room):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, payload):
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = urlsplit(self.path).path
            files = {"/": ("index.html", "text/html"), "/teacher": ("teacher.html", "text/html"),
                     "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css"),
                     "/terminal-keys.js": ("terminal-keys.js", "text/javascript"),
                     "/terminal.css": ("terminal.css", "text/css")}
            if path not in files:
                self.send_error(404)
                return
            filename, content_type = files[path]
            data = (WEB / filename).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            try:
                if self.headers.get_content_type() != "application/json":
                    raise ValueError()
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > MAX_BODY:
                    raise ValueError()
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict):
                    raise ValueError()
            except (ValueError, UnicodeDecodeError):
                self.reply(400, {"error": "Некорректный запрос."})
                return
            path = urlsplit(self.path).path
            if path == "/api/login":
                result = room.login(payload.get("nick"), payload.get("token", ""))
            elif path == "/api/student":
                result = room.student(payload.get("nick"), payload.get("token"), payload.get("action"), payload.get("line", ""))
            elif path == "/api/teacher":
                result = room.teacher_login(payload.get("password"))
            elif path == "/api/board":
                result = room.board(payload.get("token"))
            elif path == "/api/manage-student":
                result = room.manage_student(payload.get("token"), payload.get("nick"), payload.get("action"))
            else:
                result = (404, {"error": "Не найдено."})
            self.reply(*result)

    return Handler


def main():
    settings = load_settings()
    if not settings.get("teacher_password") or settings["teacher_password"] in {"teacher", "смени-меня"}:
        raise SystemExit("Укажите собственный teacher_password в server.toml.")
    room = WebRoom(settings)
    server = ClassroomHTTPServer((settings.get("web_host", "127.0.0.1"), settings.get("web_port", 8080)), make_handler(room))
    stop = threading.Event()
    def cleanup():
        while not stop.wait(30):
            room.prune()
    threading.Thread(target=cleanup, daemon=True).start()
    print(f"Bash-Quest: http://{server.server_address[0]}:{server.server_address[1]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        server.server_close()
        room.close()


if __name__ == "__main__":
    main()
