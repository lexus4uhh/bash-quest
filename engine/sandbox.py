from __future__ import annotations

import io
import shutil
import subprocess
import tarfile
import tempfile
import uuid
from pathlib import Path

from engine.config import EXEC_TIMEOUT, SANDBOX_IMAGE, VIRTUAL_HOME
from engine.content import materialize

CWD_MARK = "<<<CWD>>>"
EXIT_MARK = "<<<EXIT>>>"


class Sandbox:
    """One docker container per session, the world is copied into its home."""

    def __init__(self) -> None:
        self.seed = Path(tempfile.mkdtemp(prefix="bashquest-"))
        self.name = f"bashquest-{uuid.uuid4().hex[:10]}"
        self.cwd = ""
        self._started = False

    def close(self) -> None:
        if self._started:
            subprocess.run(["docker", "rm", "-f", self.name], capture_output=True)
            self._started = False
        shutil.rmtree(self.seed, ignore_errors=True)

    def __enter__(self) -> "Sandbox":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def prepare(self, tree: dict, cwd: str = "") -> None:
        self._ensure_container()
        for child in self.seed.iterdir():
            if child.is_dir() and not child.is_symlink():
                shutil.rmtree(child)
            else:
                child.unlink()
        modes: dict = {}
        materialize(tree, self.seed, modes)
        # a clean home with the world unpacked, permissions and links preserved
        self._exec("find /home/student -mindepth 1 -delete", as_root=True)
        subprocess.run(
            ["docker", "exec", "-i", "-uroot", self.name, "tar", "-xf", "-", "-C", VIRTUAL_HOME],
            input=self._archive(),
            capture_output=True,
            timeout=30,
        )
        self._exec("chown -R student:student /home/student", as_root=True)
        # tar keeps windows default bits, so restore unix defaults first
        self._exec("chmod -R u+rwX,go+rX,go-w /home/student", as_root=True)
        for rel, mode in modes.items():
            self._exec(f"chmod {mode} {self._quote(rel)}", as_root=True)
        self.cwd = cwd

    def run(self, command: str) -> dict:
        self._ensure_container()
        script = "\n".join(
            [
                f"cd '{VIRTUAL_HOME}/{self.cwd}' || exit 1",
                command,
                "__code=$?",
                f"printf '\\n%s%s\\n%s%s\\n' '{CWD_MARK}' \"$PWD\" '{EXIT_MARK}' \"$__code\"",
            ]
        )
        proc = self._exec(script)
        out_text = proc.stdout.decode("utf-8", "replace")
        err_text = proc.stderr.decode("utf-8", "replace")

        out, _, tail = out_text.rpartition(CWD_MARK)
        rest = tail.split(EXIT_MARK)
        if len(rest) != 2:
            return {"stdout": out_text, "stderr": err_text, "exit_code": proc.returncode}

        self.cwd = rest[0].strip().removeprefix(VIRTUAL_HOME).lstrip("/")
        return {
            "stdout": out.rstrip("\n"),
            "stderr": err_text,
            "exit_code": int(rest[1].strip()),
        }

    def exists(self, rel: str) -> bool:
        return self._exec(f"test -e {self._quote(rel)}").returncode == 0

    def read(self, rel: str) -> str | None:
        proc = self._exec(f"cat {self._quote(rel)}")
        if proc.returncode != 0:
            return None
        return proc.stdout.decode("utf-8", "replace")

    def _archive(self) -> bytes:
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w") as tar:
            for child in self.seed.iterdir():
                tar.add(child, arcname=child.name)
        return buffer.getvalue()

    @staticmethod
    def _quote(rel: str) -> str:
        return "'" + rel.replace("'", "'\\''") + "'"

    def _exec(self, script: str, as_root: bool = False) -> subprocess.CompletedProcess:
        user = "root" if as_root else "student"
        try:
            return subprocess.run(
                ["docker", "exec", "-u", user, self.name, "bash", "-c", script],
                capture_output=True,
                timeout=EXEC_TIMEOUT,
            )
        except subprocess.TimeoutExpired:
            return subprocess.CompletedProcess([], 124, b"", f"timeout: {EXEC_TIMEOUT}s".encode())

    def _ensure_container(self) -> None:
        if self._started:
            return
        proc = subprocess.run(
            [
                "docker", "run", "-d", "--rm",
                "--name", self.name,
                "--network", "none",
                "--memory", "128m",
                "--cpus", "0.5",
                "--pids-limit", "64",
                SANDBOX_IMAGE,
                "sleep", "infinity",
            ],
            capture_output=True,
            timeout=60,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.decode("utf-8", "replace").strip())
        self._started = True
