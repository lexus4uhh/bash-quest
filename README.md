# Bash-Quest

Bash trainer for 8th graders. Students type real commands in isolated Docker
containers through a browser terminal, and teachers use a web dashboard. The task
selector uses an experimental skill heuristic; its estimates are not calibrated
probabilities or established diagnoses.

## Run a web lesson

Install Python 3.11+ and Docker on the server, then:

```bash
pip install -r requirements.txt
docker build -t bashquest-sandbox:1 .
cp server.example.toml server.toml  # Windows: copy server.example.toml server.toml
# Set a unique teacher_password in server.toml.
python web_server.py
```

Open `http://127.0.0.1:8080/` for the student terminal and
`http://127.0.0.1:8080/teacher` for the teacher dashboard. For a classroom, set
`web_host = "0.0.0.0"` in `server.toml` and give students the server's LAN address.
Students need only a browser. The server uses plain HTTP: use it only on a trusted
classroom network, or put it behind HTTPS before using an untrusted network.

Each student's resume secret is kept in the browser tab's session storage. Reloading
the same tab can resume a session; clearing or closing the tab can lose the secret.
Sessions expire after `idle_minutes`. The teacher dashboard shows current activity,
not a validated skill report or before/after diagnostic.

The browser terminal submits one line at a time to a real Bash process in Docker.
The current directory is preserved, but shell variables, interactive editors and
other stateful terminal programs are not supported between lines.
Use Up/Down for command history, Ctrl+Left/Right to move by word,
Ctrl+Backspace/Delete to delete by word, and Ctrl+L to clear the display.
Browser or operating-system shortcuts may override some key combinations.

In the teacher dashboard, **Завершить** ends one live session and discards its
in-memory progress while preserving the journal. **Удалить данные** ends the
current session, if any, and deletes every CSV journal row for the entered
nickname, including earlier lessons. Since nicknames can be reused, check the
nickname carefully. Deletion does not remove copies or backups of the CSV.
Only run one server process against a journal at a time: its write and deletion
locks do not coordinate with other processes.

The original terminal client and JSON-lines server remain available with
`python server.py` and `python client.py --host HOST`.

## Run alone, without a server

```
python cli.py
```

The same session, straight in one terminal. Handy while writing content.

## Original terminal server sessions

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
python -m pytest -q     # includes Docker integration tests
python smoke.py         # every task solved by its own hint, plus a negative check
node tests/test_browser.js  # student session recovery (requires Node.js)
python load_test.py --students 25  # isolated local HTTP and Docker load test
```

The load test starts a temporary local server, uses disposable nicknames and a
temporary journal, and removes its containers afterward. It reports per-request
latencies and failures; results depend on the machine and are not a capacity
guarantee. It exercises simultaneous login, task setup, `pwd`, and the next task.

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
web_server.py       browser-facing server, student sessions and teacher dashboard
web/                browser terminal and teacher dashboard
server.py           original asyncio terminal server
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
- a read-only container filesystem with size-limited writable home and `/tmp`;
- command output is capped and commands run under a timeout; detached background
  processes and classroom load still need evaluation on the target server;
- the world is packed into a tar stream on the host and unpacked inside the container,
  so file modes and symlinks survive (a Windows bind mount would drop them);
- before every task the previous container is removed and a fresh container is
  created, so background processes and `/tmp` are cleared along with the home;
- each command runs as `docker exec`, the working directory is kept in Python because
  `cd` does not survive a new shell;
- a server holds one container per live nick, so 25 students need about 4 GB of memory;
- if the image is missing, `python smoke.py` fails with a clear docker error.

## Content

Schema is described in [ContentSchema.md](ContentSchema.md). `content/` is meant to grow:
new atoms, worlds and tasks need no code changes, only `python smoke.py` and
`python -m pytest -q` to confirm the bank is still consistent.

The CSV journal contains nicknames and is not necessarily anonymous. Keep it local,
restrict access and agree on a retention period with the school before collecting data.
