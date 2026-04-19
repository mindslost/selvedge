# TRK-004: AI Integration (MCP) - Implementation Plan

## Objective
Enable AI agents to interact with Selvedge by implementing a Model Context Protocol (MCP) server. This server will wrap core DAL functionalities as "tools" that can be used by an AI to manage tasks on behalf of the user.

## Key Files & Context
- `src/selvedge/mcp_server.py`: The FastMCP server definition.
- `src/selvedge/cli.py`: The `slv mcp-start` command to start the server.
- `src/selvedge/dal.py`: Core logic for task operations.

## Implementation Steps

### 1. MCP Server Setup (`src/selvedge/mcp_server.py`)
- Initialize a `FastMCP` instance named "selvedge".
- Implement a setup callback to initialize the `DAL` instance.
- Define tools:
  - `@mcp.tool()` `create_task(title, priority, workspace, tags, due_date)`
  - `@mcp.tool()` `get_tasks(status, workspace)`
  - `@mcp.tool()` `complete_task(task_id)`
  - `@mcp.tool()` `search_tasks(query)`
  - `@mcp.tool()` `undo()`

### 2. Tool Logic Integration
- Map each MCP tool to its corresponding `DAL` method.
- Ensure tool inputs are correctly typed to enable FastMCP to generate accurate JSON schema for AI agents.
- Format tool outputs for better agent understanding (e.g., summary string + JSON list).

### 3. CLI Command
- Add a new command `mcp-start` to `slv` (`src/selvedge/cli.py`).
- Implement it to call the FastMCP server's `run()` method (which uses stdio by default).

### 4. Verification & Testing
- Use the MCP Inspector (`npx @modelcontextprotocol/inspector`) to manually verify tool functionality.
- Confirm that an AI agent using these tools can successfully create, list, and complete tasks in a real Selvedge database.

## Verification & Testing
- Start the server and run a sequence of tool calls using the MCP inspector.
- Verify state changes in the Selvedge database via the `slv list` CLI command.
