# TRK-001: Foundation - Specification

## Overview
This track provides the essential building blocks for Selvedge. It establishes the project structure, dependency management, and the core data layer.

## Requirements
- Python 3.12+ project with `pyproject.toml`.
- SQLite database with FTS5 and foreign key support.
- Relational schema for workspaces, tasks, subtasks, tags, and action logs.
- Data Access Layer (DAL) supporting:
  - Workspace CRUD.
  - Task CRUD with tag support.
  - SQLite FTS5 full-text search.
  - Basic undo/redo via action logs.
- Comprehensive unit tests with `pytest`.

## Technical Choices
- **Build System:** `hatchling` (modern, lightweight).
- **ID Generation:** `shortuuid` (8-char IDs for better UX in CLI).
- **Search:** SQLite FTS5 (high performance, zero external dependencies).
- **Undo/Redo:** Action logging with state serialization (JSON).
