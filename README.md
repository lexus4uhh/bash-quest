# Bash-Quest

Adaptive bash trainer for 8th graders. A student runs real commands in an isolated
directory, the answer is judged by the resulting file-system state, and the next task
is picked by the weakest skill with success probability near 50%.

## Run

```
pip install -r requirements.txt
docker build -t bashquest-sandbox:1 .
streamlit run app.py
```

## Check

```
python -m pytest -q     # engine tests
python smoke.py         # every task solved by its own hint, plus a negative check
```

## Layout

```
app.py              streamlit screen: task, run, check, hints, progress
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
```

## Sandbox

`engine/sandbox.py` runs every session in its own Docker container built from
`Dockerfile`:

```
docker build -t bashquest-sandbox:1 .
```

- one container per session, `--network none`, 128 MB, 0.5 CPU, 64 pids, user `student`;
- the world is packed into a tar stream on the host and unpacked inside the container,
  so file modes and symlinks survive (a Windows bind mount would drop them);
- before every task the home directory is wiped and the world is unpacked again, so tasks
  never leak into each other;
- each command runs as `docker exec`, the working directory is kept in Python because
  `cd` does not survive a new shell;
- if the image is missing, `python smoke.py` fails with a clear docker error.

The image has to exist before the app starts. Docker Desktop must be running.

## Content

Schema is described in [ContentSchema.md](ContentSchema.md). `content/` is meant to grow:
new atoms, worlds and tasks need no code changes, only `python smoke.py` and
`python -m pytest -q` to confirm the bank is still consistent.
