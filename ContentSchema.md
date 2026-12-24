## Content schema (v1)

### `atoms.json`

```json
{
  "version": 1,
  "atoms": {
    "FS.U": {
      "title": "Ориентироваться в дереве папок",
      "domain": "FS",
      "op": "U",
      "description": "Понимать, где находится текущая папка и как устроено дерево директорий."
    }
  }
}
```

domain: {FS, PATH, NAV, FILE, VIEW, SEARCH}

op: {R, K, A, U, C, D}.

### `worlds.json`

```json
{
  "version": 1,
  "worlds": {
    "nav_basic": {
      "cwd": "",
      "tree": {
        "readme.txt": "Добро пожаловать в песочницу!\nЗдесь можно пробовать команды безопасно.\n",
        "docs": {
          "notes.md": "# Заметки\nкупить хлеб\nпозвонить маме\n",
          "plan.txt": "понедельник: математика\n"
        },
        "pics": {},
        "tmp": {}
      },
      "setup": []
    }
  }
}
```

- A string value is a file with that content.
- An object value is a directory.
- `cwd` is relative to the home directory; `""` means the home directory itself.
- `setup` is reserved for future use and is not executed by the current engine.

### `tasks.json`

```json
{
  "version": 1,
  "tasks": [
    {
      "id": "nav_001",
      "version": 1,
      "primary_atom": "NAV.K",
      "type": "typed",
      "difficulty": -0.6,
      "world": "nav_basic",
      "prompt": "Ты оказался в незнакомом терминале. Выясни, в какой папке ты сейчас находишься.",
      "help_hint": true,
      "hints": [
        "Не помнишь, где ты? Посмотри справку: help pwd (или pwd --help).",
        "Команда называется pwd (print working directory).",
        "Введи: pwd"
      ],
      "check": { "last_stdout_contains": "/home/student" },
      "explanation": "pwd показывает полный путь до папки, в которой ты находишься."
    }
  ]
}
```

`world` may be a name, an inline world object, or a name plus a `patch`.

`help_hint: true` marks a task whose first hint is only a pointer to
`--help` / `help <cmd>`: it is shown like any hint but does not count against
mastery. The last hint of a typed task is the answer (`Введи: ...`); showing it
zeroes the mastery weight, as before.

Optional fields printed in the task header of the terminal:

| Field | Type | Meaning |
|---|---|---|
| `context` | string | short situation, why the task matters |
| `goal` | string | what to achieve, in one phrase |
| `given` | string | what is already there |
| `accepts` | list of strings | how the answer is accepted, one line each |
| `constraints` | list of strings | restrictions and allowed shortcuts |
| `trains` | list of strings | what exactly the task drills, for the content author |
| `time_estimate` | int | expected minutes |

`primary_atom` is the only atom updated by a response; secondary tagging is
planned for later.

Supported `check` fields:

| Field | Meaning |
|---|---|
| `cwd` | required working directory (relative to home) |
| `exists` / `not_exists` | paths that must / must not exist |
| `contains` / `absent` | substrings required in / forbidden from files |
| `file_equals` | mapping of file paths to their exact required content |
| `last_stdout_contains` / `last_stdout_not_contains` | text in the last command's output |
| `last_stdout_contains_all` | list of strings all required in the last command's output |
| `last_stdout_equals` | exact last command output, excluding trailing newlines |
| `answer_index` | correct option index for multiple-choice tasks |
