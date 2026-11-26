# Bash Course - Adaptive Bash Course for 8th Graders

An adaptive learning course that teaches the Unix command line (bash) to
13–14-year-old students by running real commands in an isolated sandbox.

The course is not a fixed sequence of lessons. Each student is evaluated on a
set of fine-grained skills, and the next task is selected to match their current
level - hard enough to be useful, easy enough not to frustrate.

## Why

School students meet the terminal with wildly different preparation levels.
A single "difficulty level" per student is too coarse: one student can navigate
directories confidently and still fail at pipes. This project models knowledge
per skill instead of per student.

## Core ideas

**Skill atom**:

The smallest separately measurable skill, e.g. NAV.K = "type `cd`/`pwd` from memory". Mastery is tracked per atom, not per course.


**Domain x Operation**:

An atom is the intersection of a content domain (NAV, FILE, SEARCH, …) and a cognitive operation ('K'now, 'A'pply, 'U'nderstand, 'D'ebug). This keeps the skill map systematic and prevents both gaps and duplication.

**World**:

A named initial file-system state. Tasks reference a world instead of describing a tree each time, so a whole module shares one coherent scenario.

**State-based checking**:

The answer is judged by the resulting file-system state, not by the exact command typed. `cp a b` and `cat a > b` are both accepted if the state is right.

**Adaptive selection**:

The next task maximises `deficit * p(1−p)` - the skill with the largest gap, at a difficulty where success probability is near 50%.

## Content schema

See [Content schema](ContentSchema.md)

## Sandbox (plans)

Commands run inside a Docker container per student session:

- `--network none` - no network access from the sandbox
- memory, CPU and process limits
- execution timeout per command
- only the session directory is mounted, as `/home/student`

State is created from a world definition before each task and can be reset to
that snapshot at any time.

## Roadmap (plans)

1. **Content bank** - skills, worlds, tasks.
2. **Sandbox** - Docker image and Python wrapper (`fs_sandbox.py`).
3. **Checking** - state-based checker and content validator.
4. **Adaptation** - Beta(alpha, beta) mastery model and task selector.
5. **Interface** - Streamlit screens, hints, progress view.
6. **Logging** - response log in CSV for analysis.
7. **Pilot** - 5–10 students, calibration of task difficulty.

## Stack (plans)

- **Python 3.11+**
- **Streamlit** - UI, no separate frontend
- **Docker** - command execution sandbox
- **pytest** - tests for the engine

## License

See [LICENSE](LICENSE).