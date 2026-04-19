# TRK-004: AI Integration (MCP) - Specification

## Overview
This track provides AI integration for Selvedge via the Model Context Protocol (MCP). It exposes the Data Access Layer (DAL) through a FastMCP server, allowing AI agents to interact with tasks directly.

## Requirements
- An MCP server executable via `slv mcp-start`.
- AI Agent Tools:
  - `list_tasks`: Retrieve tasks, optionally filtered by status or workspace.
  - `create_task`: Create a new task with title, priority, due date, tags, etc.
  - `complete_task`: Mark a specific task as completed by ID.
  - `search_tasks`: Perform a full-text search across all tasks.
  - `undo_action`: Undo the last state-changing action.
- Tools should return JSON-serializable structured data (or clear strings) to the AI agent.

## Technical Choices
- **Protocol Framework:** `fastmcp` (for rapid and typing-driven MCP server scaffolding).
- **Communication:** Standard stdio for seamless integration into most AI clients (like Claude Desktop or Cursor).
- **Database Path:** Resolves dynamically using `get_default_db_path()`.
