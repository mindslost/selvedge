from fastmcp import FastMCP
from typing import List, Optional
from datetime import datetime
from .db import Database, get_default_db_path
from .dal import DAL, Task, Workspace

# Initialize FastMCP
mcp = FastMCP("selvedge")

def get_dal() -> DAL:
    db_path = get_default_db_path()
    db = Database(db_path)
    return DAL(db)

@mcp.tool()
def create_task(
    title: str,
    workspace: Optional[str] = None,
    description: Optional[str] = None,
    priority: str = "medium",
    due_date: Optional[str] = None,
    tags: Optional[List[str]] = None
) -> str:
    """
    Create a new task in Selvedge.
    
    Args:
        title: Task title
        workspace: Optional workspace name
        description: Optional task description
        priority: Task priority (low, medium, high)
        due_date: Optional due date in YYYY-MM-DD format
        tags: Optional list of tags
    """
    dal = get_dal()
    ws_id = None
    if workspace:
        ws = dal.get_or_create_workspace(workspace)
        ws_id = ws.id
    
    dt_due = None
    if due_date:
        try:
            dt_due = datetime.strptime(due_date, "%Y-%m-%d")
        except ValueError:
            return "Error: Invalid date format. Use YYYY-MM-DD."
            
    task = Task(
        title=title,
        workspace_id=ws_id,
        description=description,
        priority=priority,
        due_date=dt_due,
        tags=tags or []
    )
    dal.create_task(task)
    return f"Task created successfully with ID: {task.id}"

@mcp.tool()
def list_tasks(
    status: Optional[str] = "pending",
    workspace: Optional[str] = None,
    all_tasks: bool = False
) -> str:
    """
    List tasks from Selvedge.
    
    Args:
        status: Filter by status (pending, completed)
        workspace: Optional workspace name
        all_tasks: If true, show all tasks regardless of status
    """
    dal = get_dal()
    ws_id = None
    if workspace:
        ws = dal.get_workspace_by_name(workspace)
        if not ws:
            return f"Error: Workspace '{workspace}' not found."
        ws_id = ws.id
        
    tasks = dal.list_tasks(workspace_id=ws_id, status=status, all_tasks=all_tasks)
    
    if not tasks:
        return "No tasks found."
        
    res = []
    for t in tasks:
        res.append(f"- [{t.id}] {t.title} (Status: {t.status}, Priority: {t.priority})")
    
    return "\n".join(res)

@mcp.tool()
def complete_task(task_id: str) -> str:
    """
    Mark a task as completed.
    
    Args:
        task_id: The ID of the task to complete
    """
    dal = get_dal()
    if dal.update_task(task_id, status="completed", completed_at=datetime.now()):
        return f"Task {task_id} marked as completed."
    return f"Error: Task {task_id} not found."

@mcp.tool()
def search_tasks(query: str) -> str:
    """
    Search for tasks using full-text search.
    
    Args:
        query: The search query string
    """
    dal = get_dal()
    tasks = dal.search_tasks(query)
    
    if not tasks:
        return "No matching tasks found."
        
    res = []
    for t in tasks:
        res.append(f"- [{t.id}] {t.title} (Status: {t.status})")
    
    return "\n".join(res)

@mcp.tool()
def undo_action() -> str:
    """
    Undo the last state-changing action in Selvedge.
    """
    dal = get_dal()
    if dal.undo():
        return "Last action undone successfully."
    return "Nothing to undo."

def run_server():
    mcp.run()
