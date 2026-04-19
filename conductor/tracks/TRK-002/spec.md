# TRK-002: Hardcore Mode (CLI) - Specification

## Overview
This track provides the "Hardcore mode" interface for Selvedge. It exposes the Data Access Layer (DAL) through a fast, typed CLI using the Typer framework.

## Requirements
- Comprehensive CLI command set: `add`, `list`, `edit`, `delete`, `do`, `undo`, `search`.
- Support for workspace-aware task creation and filtering.
- Support for priority-based task creation and filtering.
- Visual task display using Rich for tables and formatting.
- Error handling for common database operations.
- Shell autocompletion support (via Typer).
- Multi-tag support for tasks via `--tag`.
- Full undo/redo capability from the CLI.

## Technical Choices
- **CLI Framework:** `typer` (modern, typed, fast).
- **Formatting:** `rich` (for tables and terminal visuals).
- **Database Path:** Resolves to `~/.selvedge/selvedge.db` via `get_default_db_path`.
- **Validation:** Typer's type hinting for CLI arguments and options.
