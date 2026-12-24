from __future__ import annotations

import io
import shlex
import shutil
import subprocess
import tarfile
import tempfile
import threading
import uuid
from pathlib import Path

from engine.config import EXEC_TIMEOUT, SANDBOX_IMAGE, VIRTUAL_HOME
from engine.content import materialize

CWD_MARK = "<<<CWD>>>"
EXIT_MARK = "<<<EXIT>>>"
OUTPUT_LIMIT = 256 * 1024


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
        self._require_success(self._exec("find /home/student -mindepth 1 -delete", as_root=True), "clear world")
        archive = subprocess.run(
            ["docker", "exec", "-i", "-uroot", self.name, "tar", "-xf", "-", "-C", VIRTUAL_HOME],
            input=self._archive(),
            capture_output=True,
            timeout=30,
        )
        self._require_success(archive, "extract world")
        self._require_success(self._exec("chown -R student:student /home/student", as_root=True), "set ownership")
        # tar keeps windows default bits, so restore unix defaults first
        self._require_success(self._exec("chmod -R u+rwX,go+rX,go-w /home/student", as_root=True), "set permissions")
        for rel, mode in modes.items():
            self._require_success(self._exec(f"chmod {self._quote(mode)} {self._quote(rel)}", as_root=True), "set file mode")
        self.cwd = cwd

    def run(self, command: str) -> dict:
        self._ensure_container()
        script = "\n".join(
            [
                f"cd {self._quote(f'{VIRTUAL_HOME}/{self.cwd}')} || exit 1",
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

        try:
            exit_code = int(rest[1].strip())
        except ValueError:
            return {"stdout": out_text, "stderr": err_text, "exit_code": proc.returncode}

        path = rest[0].strip()
        if path != VIRTUAL_HOME and not path.startswith(VIRTUAL_HOME + "/"):
            return {"stdout": out.rstrip("\n"), "stderr": (err_text + "\nВыход за пределы домашней папки не сохраняется.").strip(), "exit_code": 1}
        self.cwd = path.removeprefix(VIRTUAL_HOME).lstrip("/")
        return {
            "stdout": out.rstrip("\n"),
            "stderr": err_text,
            "exit_code": exit_code,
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
        return shlex.quote(rel)

    @staticmethod
    def _require_success(proc: subprocess.CompletedProcess, step: str) -> None:
        if proc.returncode != 0:
            raise RuntimeError(f"{step}: {proc.stderr.decode('utf-8', 'replace').strip()}")

    def _exec(self, script: str, as_root: bool = False) -> subprocess.CompletedProcess:
        user = "root" if as_root else "student"
        args = ["docker", "exec", "-u", user, self.name, "timeout", "-k", "1", str(EXEC_TIMEOUT), "bash", "-c", script]
        proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL)
        buffers = [bytearray(), bytearray()]
        truncated = [False, False]

        def drain(stream, index):
            while True:
                chunk = stream.read1(8192)
                if not chunk:
                    break
                remaining = max(0, OUTPUT_LIMIT - len(buffers[index]))
                buffers[index].extend(chunk[:remaining])
                if len(chunk) > remaining:
                    truncated[index] = True

        readers = [threading.Thread(target=drain, args=(stream, index), daemon=True)
                   for index, stream in enumerate((proc.stdout, proc.stderr))]
        for reader in readers:
            reader.start()
        try:
            code = proc.wait(timeout=EXEC_TIMEOUT + 3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            code = 124
        for reader in readers:
            reader.join()
        out, err = (bytes(buffer) for buffer in buffers)
        if any(truncated):
            err += b"\noutput truncated"
        if code == 124:
            err += f"\ntimeout: {EXEC_TIMEOUT}s".encode()
        return subprocess.CompletedProcess(args, code, out, err)

    def _ensure_container(self) -> None:
        if self._started:
            return
        proc = subprocess.run(
            [
                "docker", "run", "-d", "--rm",
                "--name", self.name,
                "--network", "none",
                "--read-only",
                "--tmpfs", "/home/student:rw,size=64m,uid=1000,gid=1000,mode=0700",
                "--tmpfs", "/tmp:rw,size=32m,mode=1777",
                "--security-opt", "no-new-privileges",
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
