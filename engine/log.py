from __future__ import annotations

import csv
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
