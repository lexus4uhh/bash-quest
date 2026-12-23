# Bash-Quest

Adaptive bash trainer for 8th graders. A student types real commands in an isolated
container, the answer is judged by the resulting file-system state, and the next task
is picked by the weakest skill with success probability near 50%.

The interface is a plain terminal: a task header, then a live shell prompt.

## Run a lesson

One machine is the server, students and the teacher connect to it over the local
network.

```
pip install -r requirements.txt
docker build -t bashquest-sandbox:1 .
copy server.example.toml server.toml   # then set the teacher password
python server.py
```

Every client needs this repository (or the built exe) and nothing else:

```
python client.py --host 10.8.115.3            # student
python client.py --host 10.8.115.3 --teacher  # teacher, asks for the password
```

The server prints its port. If students cannot connect, allow the port once, from an
admin console:

```
netsh advfirewall firewall add rule name="bashquest" dir=in action=allow protocol=TCP localport=8765
```

Windows needs Python 3.10+ and Docker Desktop running. Use a console with a Unicode
font and UTF-8 code page (`chcp 65001`) so the task text looks right.

## Run alone, without a server

```
python cli.py
```

The same session, straight in one terminal. Handy while writing content.

## Sessions and the teacher

- a student picks a nick, 2-16 characters, latin letters, digits, `-` and `_`;
- the nick is unique for the lifetime of the server process and is the resume key:
  closing the window and coming back with the same nick returns to the same task, the
  same skill estimates and the same working directory;
- a session that stays offline for longer than `idle_minutes` is dropped, its container
  is removed, and the nick starts from the beginning;
- at most `max_students` sessions at once, the next student gets a polite refusal;
- the teacher sees a live table: nick, current task, skill, solved, attempts, hints and
  the last line typed. Refreshed once a second, `~` marks a student who is offline.

Settings live in `server.toml` next to `server.py`; it is not committed, only
`server.example.toml` is:

```
port = 8765
teacher_password = "смени-меня"
max_students = 25
idle_minutes = 15
```

## Wire protocol

One JSON object per line, both directions. The client only prints what the server sends,
so colours and layout live in one place.

Client to server: `{"type":"login","nick":"masha","colour":true}`,
`{"type":"teacher","password":"..."}`, `{"type":"line","text":"cd docs"}`.

Server to client: `text` (print as is), `prompt` (print, then read a line and send it
back), `enter` (print, then wait for an empty line to load the next task), `board`
(teacher table), `error`, `bye`.

## Check

```
python -m pytest -q     # engine tests
python smoke.py         # every task solved by its own hint, plus a negative check
```

## Session

```
--------------------------------------------------------------------------
задание 2 из 37  NAV.K · Воспроизвести команды навигации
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
| `/hint` | show the next hint, up to three; a help pointer is free |
| `/next` | skip to the next task |
| `/quit` | leave |

Multiple-choice tasks (`fs_001`, `search_001`) print numbered options: type a number
to pick one, then `/check`.

The prompt shows the real working directory, so `cd` is visible and the next command
runs exactly where the previous one ended.

## Files

```
server.py           asyncio server: nick login, resume, teacher board
client.py           thin tcp client for students and the teacher
cli.py              the same session in one terminal, no network
smoke.py            runs the whole content bank end to end
engine/
  config.py         paths and constants
  content.py        atoms, worlds, tasks, world patch, materialize
  session.py        one student run, returns text instead of printing it
  sandbox.py        docker container per session, cwd survives between commands
  checker.py        state-based check
  ansi.py           colour palette and windows vt mode
  console.py        line reader with history and a plain fallback
  validate.py       content schema checks
  mastery.py        beta posterior per atom
  selector.py       next task by deficit and information
  log.py            attempt log with the nick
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
- a server holds one container per live nick, so 25 students need about 4 GB of memory;
- if the image is missing, `python smoke.py` fails with a clear docker error.

## Content

Schema is described in [ContentSchema.md](ContentSchema.md). `content/` is meant to grow:
new atoms, worlds and tasks need no code changes, only `python smoke.py` and
`python -m pytest -q` to confirm the bank is still consistent.
