import typer
from rich.console import Console
from rich.table import Table
from typing import List, Optional
from datetime import datetime
from .db import Database, get_default_db_path
from .dal import DAL, Task, Workspace

app = typer.Typer(help="Selvedge: Keep your day from falling apart.")
console = Console()

def get_dal() -> DAL:
    db_path = get_default_db_path()
    db = Database(db_path)
    return DAL(db)

def format_tasks(tasks: List[Task], dal: DAL):
    if not tasks:
        console.print("[yellow]No tasks found.[/yellow]")
        return

    table = Table(title="Selvedge Tasks", show_lines=True)
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Workspace", style="magenta")
    table.add_column("Title", style="white")
    table.add_column("Description", style="dim white", width=30)
    table.add_column("Status", style="green")
    table.add_column("Priority", style="red")
    table.add_column("Tags", style="blue")
    table.add_column("Due Date", style="yellow")

    workspaces = {ws.id: ws.name for ws in dal.list_workspaces()}

    for task in tasks:
        ws_name = workspaces.get(task.workspace_id, "None")
        tags = ", ".join(task.tags)
        due = str(task.due_date) if task.due_date else "-"
        
        status_style = "green" if task.status == "completed" else "white"
        priority_style = "red" if task.priority == "high" else ("yellow" if task.priority == "medium" else "blue")

        table.add_row(
            task.id,
            ws_name,
            task.title,
            task.description or "-",
            f"[{status_style}]{task.status}[/{status_style}]",
            f"[{priority_style}]{task.priority}[/{priority_style}]",
            tags,
            due
        )

    console.print(table)

@app.callback()
def callback():
    """
    Selvedge CLI: Tightly woven task management.
    """
    pass

@app.command()
def add(
    title: str = typer.Argument(..., help="Task title"),
    workspace: Optional[str] = typer.Option(None, "--workspace", "-w", help="Workspace name"),
    description: Optional[str] = typer.Option(None, "--description", "-d", help="Task description"),
    priority: str = typer.Option("medium", "--priority", "-p", help="Task priority (low, medium, high)"),
    due: Optional[str] = typer.Option(None, "--due", help="Due date (YYYY-MM-DD)"),
    tags: Optional[List[str]] = typer.Option(None, "--tag", "-t", help="Tags for the task")
):
    """
    Add a new task.
    """
    dal = get_dal()
    ws_id = None
    if workspace:
        ws = dal.get_or_create_workspace(workspace)
        ws_id = ws.id

    due_date = None
    if due:
        try:
            due_date = datetime.strptime(due, "%Y-%m-%d")
        except ValueError:
            console.print("[red]Invalid date format. Use YYYY-MM-DD.[/red]")
            raise typer.Exit(code=1)

    task = Task(
        title=title,
        workspace_id=ws_id,
        description=description,
        priority=priority,
        due_date=due_date,
        tags=tags or []
    )
    dal.create_task(task)
    console.print(f"[green]Task added with ID: {task.id}[/green]")

@app.command(name="list")
def list_tasks(
    status: Optional[str] = typer.Option("pending", "--status", help="Filter by status"),
    workspace: Optional[str] = typer.Option(None, "--workspace", "-w", help="Filter by workspace"),
    all: bool = typer.Option(False, "--all", "-a", help="Show all tasks regardless of status")
):
    """
    List tasks.
    """
    dal = get_dal()
    ws_id = None
    if workspace:
        ws = dal.get_workspace_by_name(workspace)
        if not ws:
            console.print(f"[red]Workspace '{workspace}' not found.[/red]")
            raise typer.Exit(code=1)
        ws_id = ws.id

    tasks = dal.list_tasks(workspace_id=ws_id, status=status, all_tasks=all)
    format_tasks(tasks, dal)

@app.command()
def edit(
    task_id: str = typer.Argument(..., help="Task ID to edit"),
    title: Optional[str] = typer.Option(None, "--title", help="New title"),
    description: Optional[str] = typer.Option(None, "--description", "-d", help="New description"),
    priority: Optional[str] = typer.Option(None, "--priority", "-p", help="New priority"),
    status: Optional[str] = typer.Option(None, "--status", help="New status"),
    workspace: Optional[str] = typer.Option(None, "--workspace", "-w", help="New workspace name"),
    due: Optional[str] = typer.Option(None, "--due", help="New due date (YYYY-MM-DD)")
):
    """
    Edit an existing task.
    """
    dal = get_dal()
    updates = {}
    if title: updates["title"] = title
    if description: updates["description"] = description
    if priority: updates["priority"] = priority
    if status: updates["status"] = status
    if workspace is not None:
        if workspace == "":
            updates["workspace_id"] = None
        else:
            ws = dal.get_or_create_workspace(workspace)
            updates["workspace_id"] = ws.id
    if due:
        try:
            updates["due_date"] = datetime.strptime(due, "%Y-%m-%d")
        except ValueError:
            console.print("[red]Invalid date format. Use YYYY-MM-DD.[/red]")
            raise typer.Exit(code=1)

    if dal.update_task(task_id, **updates):
        console.print(f"[green]Task {task_id} updated.[/green]")
    else:
        console.print(f"[red]Task {task_id} not found.[/red]")
        raise typer.Exit(code=1)

@app.command()
def do(task_id: str = typer.Argument(..., help="Task ID to complete")):
    """
    Complete a task.
    """
    dal = get_dal()
    if dal.update_task(task_id, status="completed", completed_at=datetime.now()):
        console.print(f"[green]Task {task_id} marked as completed.[/green]")
    else:
        console.print(f"[red]Task {task_id} not found.[/red]")
        raise typer.Exit(code=1)

@app.command()
def delete(task_id: str = typer.Argument(..., help="Task ID to delete")):
    """
    Delete a task.
    """
    dal = get_dal()
    if dal.delete_task(task_id):
        console.print(f"[green]Task {task_id} deleted.[/green]")
    else:
        console.print(f"[red]Task {task_id} not found.[/red]")
        raise typer.Exit(code=1)

@app.command()
def undo():
    """
    Undo the last action.
    """
    dal = get_dal()
    if dal.undo():
        console.print("[green]Last action undone.[/green]")
    else:
        console.print("[yellow]Nothing to undo.[/yellow]")

@app.command()
def search(query: str = typer.Argument(..., help="Search query (FTS5)")):
    """
    Search tasks using full-text search.
    """
    dal = get_dal()
    tasks = dal.search_tasks(query)
    format_tasks(tasks, dal)

@app.command()
def ui():
    """
    Launch the interactive TUI.
    """
    from .tui import SelvedgeApp
    dal = get_dal()
    app = SelvedgeApp(dal)
    app.run()

@app.command()
def mcp_start():
    """
    Start the Model Context Protocol (MCP) server.
    """
    from .mcp_server import run_server
    run_server()

@app.command()
def version():
    """
    Show the version of Selvedge.
    """
    typer.echo("Selvedge version 0.1.0")

if __name__ == "__main__":
    app()

def main():
    app()
