# Bash-Quest

Adaptive bash trainer for 8th graders. A student types real commands in an isolated
container, the answer is judged by the resulting file-system state, and the next task
is picked by the weakest skill with success probability near 50%.

The interface is a plain terminal: a task header, then a live shell prompt.

## Run

```
pip install -r requirements.txt
docker build -t bashquest-sandbox:1 .
python cli.py
```

Windows needs Python 3.10+ and Docker Desktop running. Use a console with a Unicode
font and UTF-8 code page (`chcp 65001`) so the task text and box drawing look right.

## Check

```
python -m pytest -q     # engine tests
python smoke.py         # every task solved by its own hint, plus a negative check
```

## Session

```
--------------------------------------------------------------------------
задание 2 из 15  NAV.K · Знать команду перехода
...
--------------------------------------------------------------------------
student@bash:~$ cd docs
student@bash:~/docs$ /check
Верно!
```

Everything that does not start with a slash goes to the sandbox as a shell command.
Slash commands are the trainer's own actions:

| Command | Action |
|---|---|
| `/check` | check the current state of the world against the task |
| `/hint` | show the next hint, up to three |
| `/next` | skip to the next task |
| `/quit` | leave |

Multiple-choice tasks (`fs_001`, `search_001`) print numbered options: type a number
to pick one, then `/check`.

The prompt shows the real working directory, so `cd` is visible and the next command
runs exactly where the previous one ended.

## Files

```
cli.py              terminal session: task header, prompt, slash actions
smoke.py            runs the whole content bank end to end
engine/
  config.py         paths and constants
  content.py        atoms, worlds, tasks, world patch, materialize
  sandbox.py        docker container per session, cwd survives between commands
  checker.py        state-based check
  validate.py       content schema checks
  mastery.py        beta posterior per atom
  selector.py       next task by deficit and information
  log.py            anonymous attempt log
content/            atoms.json, worlds.json, tasks.json
tests/              pytest
docs/               passport, plan, math notes
```

## Sandbox

`engine/sandbox.py` runs every session in its own Docker container built from
`Dockerfile`:

- one container per session, `--network none`, 128 MB, 0.5 CPU, 64 pids, user `student`;
- the world is packed into a tar stream on the host and unpacked inside the container,
  so file modes and symlinks survive (a Windows bind mount would drop them);
- before every task the home directory is wiped and the world is unpacked again, so tasks
  never leak into each other;
- each command runs as `docker exec`, the working directory is kept in Python because
  `cd` does not survive a new shell;
- if the image is missing, `python smoke.py` fails with a clear docker error.

## Content

Schema is described in [ContentSchema.md](ContentSchema.md). `content/` is meant to grow:
new atoms, worlds and tasks need no code changes, only `python smoke.py` and
`python -m pytest -q` to confirm the bank is still consistent.
