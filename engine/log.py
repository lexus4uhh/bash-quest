from __future__ import annotations

import csv
import os
import tempfile
import threading
import uuid
from datetime import datetime, timezone

from engine.config import RESPONSES_CSV

_LOCK = threading.Lock()

FIELDS = [
    "ts",
    "nickname",
    "session",
    "task_id",
    "atom",
    "difficulty",
    "correct",
    "hints_used",
    "attempts",
    "seconds",
    "check_message",
]


def new_session() -> str:
    # A random session id does not by itself anonymise the nickname.
    return uuid.uuid4().hex[:12]


def write_row(**row) -> None:
    with _LOCK:
        RESPONSES_CSV.parent.mkdir(parents=True, exist_ok=True)
        is_new = not RESPONSES_CSV.exists()
        row.setdefault("ts", datetime.now(timezone.utc).isoformat(timespec="seconds"))
        with open(RESPONSES_CSV, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            if is_new:
                writer.writeheader()
            writer.writerow(row)


def delete_nickname(nickname: str) -> int:
    """Atomically remove every journal row for a nickname within this process."""
    with _LOCK:
        if not RESPONSES_CSV.exists():
            return 0
        with RESPONSES_CSV.open(newline="", encoding="utf-8") as source:
            reader = csv.reader(source)
            header = next(reader, None)
            if not header or "nickname" not in header:
                raise ValueError("Journal has no nickname column")
            index = header.index("nickname")
            rows = list(reader)
        if any(len(row) != len(header) for row in rows):
            raise ValueError("Journal contains a malformed row")
        kept = [row for row in rows if row[index] != nickname]
        removed = len(rows) - len(kept)
        if not removed:
            return 0
        path = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8", dir=RESPONSES_CSV.parent, delete=False) as target:
                path = target.name
                os.fchmod(target.fileno(), RESPONSES_CSV.stat().st_mode & 0o777)
                writer = csv.writer(target)
                writer.writerow(header)
                writer.writerows(kept)
                target.flush()
                os.fsync(target.fileno())
            os.replace(path, RESPONSES_CSV)
        finally:
            if path and os.path.exists(path):
                os.unlink(path)
        return removed
