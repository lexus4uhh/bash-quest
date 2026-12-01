# Bash-Quest

Adaptive bash trainer for 8th graders. A student runs real commands in an isolated
directory, the answer is judged by the resulting file-system state, and the next task
is picked by the weakest skill with success probability near 50%.

## Run

```
pip install -r requirements.txt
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
  sandbox.py        real bash in a temp home, cwd survives between commands
  checker.py        state-based check
  validate.py       content schema checks
  mastery.py        beta posterior per atom
  selector.py       next task by deficit and information
  log.py            anonymous attempt log
content/            atoms.json, worlds.json, tasks.json
tests/              pytest
```

## Sandbox

`engine/sandbox.py` runs each command in `bash -s` with `HOME` pointing at a temporary
directory, so `~` works and nothing outside is touched. The current directory is kept in
Python between calls, because `cd` does not survive a new process. The student's
`/home/student` path is rewritten to the real directory on input and back on output.

On Windows the sandbox uses `C:\Program Files\Git\bin\bash.exe`; override with `BASH_BIN`.
Docker isolation is the next step and does not change this interface.

## Content

Schema is described in [ContentSchema.md](ContentSchema.md). `content/` is meant to grow:
new atoms, worlds and tasks need no code changes, only `python smoke.py` and
`python -m pytest -q` to confirm the bank is still consistent.
