# Selvedge: Product Definition

## Vision

**Selvedge:** *The tightly woven edge of a fabric that prevents it from unraveling.*

Selvedge is a standalone terminal-based task management application designed to keep a developer's day from falling apart. It builds upon the core philosophies of TaskShell, providing a "tightly woven" experience where CLI efficiency, TUI visualization, and AI assistance work in seamless concert.

## Objective

Develop a robust, high-performance task management system that prioritizes developer ergonomics. The application provides dual UI modes (CLI/TUI), advanced custom workflows, visual planning, and deep AI agent integration, all while maintaining the structural integrity of a user's workflow.

## Background & Motivation

Developers often need robust task management without leaving their terminal workflow. Selvedge solves this by combining "Hardcore mode" (pure CLI commands) with "Friendly mode" (interactive, visual TUIs) and "Intellisense-like" autocomplete. By building a dedicated application for this, we introduce complex relational data (subtasks, workspaces, custom statuses) and high-performance visual dashboards that would clutter a generic knowledge base.

## Scope & Impact

This is a new Python project utilizing a modern terminal application stack:

* **CLI Framework:** Typer (for fast, typed command parsing and autocompletion).
* **TUI Framework:** Textual / Rich (for interactive dashboards, calendars, and visual state management).
* **Database:** SQLite with FTS5 (for relational integrity, fast querying, and full-text search).
* **AI Protocol:** FastMCP (to expose task creation and query tools to AI agents).

## Proposed Solution

### 1. Database Architecture (SQLite)

A relational schema designed for "unravel-proof" task management:

* `workspaces`: id, name, theme_color.
* `tasks`: id (shortuuid), workspace_id, title, description, status (customizable string), priority (integer/custom string), due_date, created_at, completed_at.
* `subtasks`: id, task_id, title, is_completed.
* `tags`: id, name.
* `task_tags`: task_id, tag_id.
* `action_log`: Used for the Undo/Redo feature, logging the reverse operations of every state change.

### 2. Dual UI Modes

* **Hardcore Mode (CLI):**
  * `slv add "Fix bug" --priority high --due tomorrow --workspace dev`
  * `slv do <ID>` (completes task)
  * `slv list --status pending`
  * `slv search "bug" --tags frontend`
  * `slv undo` (reverts the last action logged in `action_log`)
* **Friendly Mode (TUI):**
  * Invoked via `slv ui`.
  * A Textual application featuring:
    * **Kanban/List View:** Drag-and-drop (via keyboard bindings) task management.
    * **Visual Calendar:** A weekly/bi-weekly view of due tasks to spot workload gaps.
    * **Analytics Dashboard:** Completion rates and velocity metrics.
    * **Command Palette:** Intellisense-like popup for filtering and executing commands visually.

### 3. AI Agent Integration (MCP)

The application will bundle an MCP server (`slv mcp-start`) exposing tools like:

* `create_task(title, priority, due_date)`
* `get_tasks(workspace, status)`
* `complete_task(id)`
* *Approval Mode:* AI requests can be queued in a "pending approval" state visible in the TUI before being permanently committed to the database.

## Implementation Plan

### Phase 1: Foundation

1. Initialize Python project (`pyproject.toml`, Typer, Textual, SQLite wrapper).
2. Setup the `pytest` testing framework for unit and integration testing.
3. Design and implement the database schema (`db.py`), including the `action_log` for Undo/Redo.
4. Implement core CRUD operations in a data access layer.

### Phase 2: Hardcore Mode - Core CLI

1. Build Typer commands for `add`, `list`, `edit`, `delete`, `do` (complete), and `undo`.
2. Implement robust autocompletion scripts for shells (Zsh, Bash, Fish) to support Intellisense-like task ID and tag completion.
3. Implement Advanced Search using SQLite FTS5 for fast, filtered querying (`slv search`).

### Phase 3: Friendly Mode - TUI & Visual Planning

1. Scaffold the Textual application (`slv ui`).
2. Build the primary List/Kanban view for task management.
3. Build the Visual Calendar widget to display tasks by due date.
4. Add customizable theming support synced via a configuration file.

### Phase 4: Polish & AI Integration

1. Implement the FastMCP server with tools for AI agents to interact with the task database.
2. Add Analytics views to the CLI (`slv stats`) and TUI.
3. Finalize documentation and user onboarding flow.

## Verification & Testing

* **Database:** Unit tests for schema validation, cascading deletes, and Undo/Redo logic.
* **CLI:** Pytest tests using Typer's `CliRunner` to verify command outputs and state changes.
* **TUI:** Manual verification of keybindings, layout responsiveness, and visual state updates.
* **MCP:** Validation of AI agent tools using the official MCP inspector.

## Migration & Rollback

* **Migration:** If replacing an existing task workflow, a CLI command (`slv import`) will be provided to ingest basic formats like JSON or Markdown task lists.
* **Rollback:** The application relies on a single SQLite file, enabling trivial backups (`slv backup`) and simple rollbacks by copying the backed-up database over the active one.
