# TRK-003: Friendly Mode (TUI) - Specification

## Overview
This track provides the "Friendly mode" interface for Selvedge. It exposes the Data Access Layer (DAL) through an interactive, visual dashboard built with the Textual framework.

## Requirements
- Textual application accessible via `slv ui`.
- A visual task list or Kanban-style board to view tasks.
- A way to mark tasks as completed (`do`) directly from the UI.
- A basic command palette or input area for executing common operations (like searching).
- A Calendar or Due Date view for planning.
- Responsive layout that works within the terminal bounds.
- Integration with the existing `DAL` to read and write state.
- Custom theming support.

## Technical Choices
- **Framework:** `textual` (for building the TUI).
- **Widgets:** Utilize built-in Textual widgets (`ListView`, `ListItem`, `DataTable`, `Input`, `Header`, `Footer`).
- **State Management:** Reactive attributes in Textual to automatically update the UI when the database state changes.
