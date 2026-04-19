# TRK-003: Friendly Mode (TUI) - Implementation Plan

## Objective
Establish the interactive TUI for Selvedge using the Textual framework. This track involves scaffolding the UI, building task visualizations (Kanban/List), adding interactive controls (Input, Search), and integrating with the DAL.

## Key Files & Context
- `src/selvedge/tui.py`: The main Textual `App` and screen logic.
- `src/selvedge/cli.py`: The `slv ui` command to launch the TUI.
- `src/selvedge/widgets.py`: Custom Textual widgets for tasks, calendars, and theming.

## Implementation Steps

### 1. TUI Scaffolding (`src/selvedge/tui.py`)
- Define the main `SelvedgeApp(App)` class.
- Set up the initial `Screen` layout with `Header`, `Footer`, and a main `Container`.
- Integrate `DAL` into the TUI (likely as a class attribute or dependency).

### 2. Primary List & Task Widgets
- Build custom `TaskListItem(ListItem)` widgets that display task information compactly.
- Build a `TaskListView` to display tasks filtered by status.
- Add keybindings (e.g., `Enter` to edit, `d` to toggle complete, `Delete` to delete).

### 3. Navigation & Command Palette
- Implement a Sidebar or Tab-based navigation for switching between Workspaces and Views (List vs. Calendar).
- Add a search input that live-filters the task list using `dal.search_tasks`.

### 4. Visual Calendar & Theming
- Build a simple `CalendarView` showing task counts or items per day.
- Add basic theme support via Textual's CSS or dynamic theme changes.

### 5. CLI Integration
- Add a new `ui` command to `slv` that initializes the `App` and calls `run()`.

## Verification & Testing
- Manual testing of the TUI's responsiveness, keybindings, and state updates.
- Verify that TUI actions (e.g., completing a task) are reflected in the database and visible in the CLI.
