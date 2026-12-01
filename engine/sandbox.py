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

# git bash is reliable on windows, plain bash is fine everywhere else
BASH = os.environ.get("BASH_BIN") or (
    r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt" else "/bin/bash"
)


def _to_posix(path: Path) -> str:
    p = path.resolve().as_posix()
    if os.name == "nt":
        return f"/{p[0].lower()}{p[2:]}"
    return p


class Sandbox:
    """Runs each command in bash with cwd kept in python between calls."""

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
        try:
            proc = self._exec(script)
        except TimeoutError as exc:
            return {"stdout": "", "stderr": str(exc), "exit_code": 124}
        out_text = proc.stdout.decode("utf-8", "replace")
        err_text = proc.stderr.decode("utf-8", "replace")

        out, _, tail = out_text.rpartition(CWD_MARK)
        rest = tail.split(EXIT_MARK)
        if len(rest) != 2:
            return {"stdout": self._localize(out_text), "stderr": err_text, "exit_code": proc.returncode}

        self.cwd = rest[0].strip().removeprefix(self.posix_root).lstrip("/")
        return {
            "stdout": self._localize(out.rstrip("\n")),
            "stderr": self._localize(err_text),
            "exit_code": int(rest[1].strip()),
        }

    def _exec(self, script: str) -> subprocess.CompletedProcess:
        try:
            return subprocess.run(
                [BASH, "--norc", "--noprofile", "-s"],
                input=script.encode("utf-8"),
                capture_output=True,
                timeout=EXEC_TIMEOUT,
                cwd=str(self.root),
            )
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError(f"timeout: {EXEC_TIMEOUT}s") from exc

    def path(self, rel: str) -> Path:
        return (self.root / rel).resolve()

    def _localize(self, text: str) -> str:
        return text.replace(self.posix_root, VIRTUAL_HOME)
