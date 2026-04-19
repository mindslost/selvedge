# TRK-002: Hardcore Mode (CLI) - Implementation Plan

## Objective
Implement the Typer-based CLI for Selvedge, providing "Hardcore mode" functionality. This includes commands for adding, listing, editing, completing (`do`), deleting, and undoing tasks, as well as an advanced FTS5 search command.

## Key Files & Context
- `src/selvedge/cli.py`: The main Typer application entry point.
- `src/selvedge/db.py`: Provides `get_default_db_path`.
- `tests/test_cli.py`: Integration tests for the CLI commands using Typer's `CliRunner`.

## Implementation Steps

### 1. CLI Scaffolding (`src/selvedge/cli.py`)
- Initialize the `typer.Typer()` app.
- Implement a setup callback or dependency injection to initialize the `Database` and `DAL` instances using `get_default_db_path()`.
- Add a `--version` flag.

### 2. Core Task Commands
- `add`: Command to create a new task.
  - Arguments: `title`
  - Options: `--workspace` (string name, auto-creates if missing), `--description`, `--priority` (low/medium/high), `--due`, `--tag` (multiple).
- `list`: Command to display tasks.
  - Options: `--status` (default: pending), `--workspace`, `--all` (shows all statuses).
  - Output formatting using `rich` tables for readability.
- `edit`: Command to modify an existing task.
  - Arguments: `task_id`
  - Options: `--title`, `--description`, `--status`, `--priority`, `--due`.
- `do`: Command to quickly complete a task.
  - Arguments: `task_id`
  - Action: Sets status to "completed" and sets `completed_at`.
- `delete`: Command to remove a task.
  - Arguments: `task_id`

### 3. Advanced Commands
- `undo`: Reverts the last state change in the `action_log`.
- `search`: Executes FTS5 queries against the tasks.
  - Arguments: `query`
  - Output formatting using `rich` tables.

### 4. Autocompletion Scripts
- Document instructions on how to install shell completions via Typer (`slv --install-completion`).

### 5. Testing (`tests/test_cli.py`)
- Use `typer.testing.CliRunner`.
- Patch `get_default_db_path` to use a temporary directory or `:memory:` for isolated tests.
- Write test cases for `add`, `list`, `do`, `search`, and `undo`.

## Verification & Testing
- Run `pytest tests/test_cli.py`.
- Manually test `slv add`, `slv list`, and `slv do` from the terminal to ensure UX and Rich table formatting are satisfactory.
