from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from engine.config import EXEC_TIMEOUT, VIRTUAL_HOME
from engine.content import materialize

CWD_MARK = "<<<CWD>>>"
EXIT_MARK = "<<<EXIT>>>"


def _to_posix(path: Path) -> str:
    # wsl exposes windows drives as /mnt/<letter>/...
    p = path.resolve().as_posix()
    if os.name == "nt":
        return f"/mnt/{p[0].lower()}{p[2:]}"
    return p


class Sandbox:
    """Real bash process in an isolated temp home directory."""

    def __init__(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="bashquest-"))
        self.posix_root = _to_posix(self.root)
        self.cwd = ""

    def close(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)

    def __enter__(self) -> "Sandbox":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def prepare(self, tree: dict, cwd: str = "") -> None:
        for child in self.root.iterdir():
            if child.is_dir() and not child.is_symlink():
                shutil.rmtree(child)
            else:
                child.unlink()
        materialize(tree, self.root)
        self.cwd = cwd

    def run(self, command: str) -> dict:
        # students type /home/student, the real directory lives elsewhere
        command = command.replace(VIRTUAL_HOME, self.posix_root)
        script = "\n".join(
            [
                f"export HOME='{self.posix_root}'",
                f"cd '{self.posix_root}/{self.cwd}' || exit 1",
                command,
                "__code=$?",
                f"printf '\\n%s%s\\n%s%s\\n' '{CWD_MARK}' \"$PWD\" '{EXIT_MARK}' \"$__code\"",
            ]
        )
        out_text, err_text, code = self._exec(script)
        if out_text is None:
            return {"stdout": "", "stderr": err_text, "exit_code": 1}

        out, _, tail = out_text.rpartition(CWD_MARK)
        rest = tail.split(EXIT_MARK)
        if len(rest) != 2:
            return {"stdout": out_text, "stderr": err_text, "exit_code": code}

        self.cwd = rest[0].strip().removeprefix(self.posix_root).lstrip("/")
        return {
            "stdout": self._localize(out.rstrip("\n")),
            "stderr": self._localize(err_text),
            "exit_code": int(rest[1].strip()),
        }

    def _exec(self, script: str) -> tuple[str | None, str, int]:
        # the wsl launcher occasionally dies on a fresh temp dir, so retry
        for attempt in range(3):
            try:
                proc = subprocess.run(
                    ["bash", "-s"],
                    input=script.encode("utf-8"),
                    capture_output=True,
                    timeout=EXEC_TIMEOUT,
                    cwd=str(self.root),
                )
            except subprocess.TimeoutExpired:
                return None, f"timeout: {EXEC_TIMEOUT}s", 124
            out_text = proc.stdout.decode("utf-8", "replace")
            err_text = proc.stderr.decode("utf-8", "replace")
            if CWD_MARK in out_text or attempt == 2:
                return out_text, err_text, proc.returncode
        return None, "", 1

    def path(self, rel: str) -> Path:
        return (self.root / rel).resolve()

    def _localize(self, text: str) -> str:
        return text.replace(self.posix_root, VIRTUAL_HOME)
