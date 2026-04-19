from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, ListView, ListItem, Label, Input, ContentSwitcher, Static, Button, Select
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.binding import Binding
from .dal import DAL, Task, Workspace
from .db import Database, get_default_db_path
from typing import List, Optional
from datetime import datetime

# --- Custom Widgets ---

class TaskItem(ListItem):
    """A widget to represent a task in a list."""
    def __init__(self, task_data: Task):
        super().__init__()
        self.task_data = task_data

    def compose(self) -> ComposeResult:
        priority_class = f"priority-{self.task_data.priority}"
        status_class = "completed" if self.task_data.status == "completed" else "pending"
        
        meta_info = []
        if self.task_data.tags:
            meta_info.append(f"Tags: {', '.join(self.task_data.tags)}")
        if self.task_data.due_date:
            meta_info.append(f"Due: {self.task_data.due_date.strftime('%Y-%m-%d')}")
        
        meta_str = f" ({' | '.join(meta_info)})" if meta_info else ""

        yield Horizontal(
            Label(f"{self.task_data.priority.upper():6} ", classes=f"priority {priority_class}"),
            Label(f"{self.task_data.title}{meta_str}", classes=f"title {status_class}"),
            classes="task-header"
        )
        if self.task_data.description:
            yield Label(f"      {self.task_data.description}", classes=f"description {status_class}")

class WorkspaceItem(ListItem):
    """A widget to represent a workspace in the sidebar."""
    def __init__(self, workspace_data: Optional[Workspace]):
        super().__init__()
        self.workspace_data = workspace_data # None means "All Workspaces"

    def compose(self) -> ComposeResult:
        name = self.workspace_data.name if self.workspace_data else "All Workspaces"
        yield Label(name)

# --- Modals ---

class TaskModal(ModalScreen[Optional[dict]]):
    """Base modal for Add/Edit task."""
    def __init__(self, task_data: Optional[Task] = None, workspace_name: str = "", title: str = "Task"):
        super().__init__()
        self.task_data = task_data
        self.workspace_name = workspace_name
        self.modal_title = title

    def compose(self) -> ComposeResult:
        with Vertical(id="modal-container"):
            yield Label(self.modal_title, id="modal-title")
            yield Input(value=self.task_data.title if self.task_data else "", placeholder="Title (Required)", id="task-title")
            yield Input(value=self.task_data.description or "" if self.task_data else "", placeholder="Description", id="task-desc")
            yield Select(
                [("Low", "low"), ("Medium", "medium"), ("High", "high")], 
                value=self.task_data.priority if self.task_data else "medium", 
                id="task-priority"
            )
            
            yield Input(value=self.workspace_name, placeholder="Workspace Name", id="task-workspace")
            
            yield Input(
                value=", ".join(self.task_data.tags) if self.task_data else "", 
                placeholder="Tags (comma separated)", 
                id="task-tags"
            )
            
            due_str = self.task_data.due_date.strftime("%Y-%m-%d") if self.task_data and self.task_data.due_date else ""
            yield Input(value=due_str, placeholder="Due Date (YYYY-MM-DD)", id="task-due")
            
            with Horizontal(id="modal-buttons"):
                yield Button("Cancel", variant="error", id="cancel")
                yield Button("Save" if self.task_data else "Add", variant="success", id="submit")

    def on_mount(self) -> None:
        self.query_one("#task-title").focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.dismiss(None)
        else:
            title = self.query_one("#task-title", Input).value
            if not title:
                self.notify("Title is required", severity="error")
                return
            
            result = {
                "title": title,
                "description": self.query_one("#task-desc", Input).value,
                "priority": self.query_one("#task-priority", Select).value,
                "workspace_name": self.query_one("#task-workspace", Input).value,
                "tags": [t.strip() for t in self.query_one("#task-tags", Input).value.split(",") if t.strip()],
            }
            
            due_str = self.query_one("#task-due", Input).value
            if due_str:
                try:
                    result["due_date"] = datetime.strptime(due_str, "%Y-%m-%d")
                except ValueError:
                    self.notify("Invalid date format", severity="error")
                    return
            else:
                result["due_date"] = None
                
            self.dismiss(result)

# --- Main App ---

class SelvedgeApp(App):
    CSS = """
    Screen {
        background: #121212;
    }
    
    #main-container {
        padding: 1;
        height: 1fr;
    }

    #sidebar {
        width: 30;
        border-right: solid #333;
        padding: 1;
        background: #1a1a1a;
    }

    #sidebar Label.header {
        text-style: bold;
        width: 100%;
        text-align: center;
        margin-bottom: 1;
        color: $accent;
    }

    .status {
        width: 3;
        color: $accent;
    }

    .completed {
        text-style: strike;
        color: #555;
    }

    .priority {
        width: 8;
        text-style: bold;
    }

    .priority-high { color: red; }
    .priority-medium { color: yellow; }
    .priority-low { color: blue; }

    .title {
        width: 1fr;
    }

    .description {
        color: #888;
        text-style: italic;
        margin-left: 2;
    }

    TaskItem {
        padding: 0 1;
        height: auto;
        border-bottom: solid #222;
    }

    .task-header {
        height: 1;
    }

    TaskItem:focus {
        background: #2d4f67 !important; /* High contrast blue-grey */
    }

    TaskItem:focus Label {
        color: white !important;
        text-style: bold;
    }

    TaskItem:focus .description {
        color: #ccc !important;
        text-style: italic;
    }

    /* Keep priority visible but bold when focused */
    TaskItem:focus .priority {
        text-style: bold;
    }
    
    #search-input {
        margin-bottom: 1;
        border: tall $accent;
    }

    ContentSwitcher {
        height: 1fr;
    }

    ListView {
        height: 1fr;
        border: solid #333;
        background: #1a1a1a;
    }

    #modal-container {
        width: 60;
        height: auto;
        background: #1e1e1e;
        border: thick $accent;
        padding: 1 2;
        align: center middle;
    }

    #modal-title {
        text-align: center;
        width: 100%;
        margin-bottom: 1;
        text-style: bold;
    }

    #modal-buttons {
        margin-top: 1;
        align: center middle;
    }

    #modal-buttons Button {
        margin: 0 1;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("a", "add_task", "Add"),
        Binding("e", "edit_task", "Edit"),
        Binding("d", "toggle_complete", "Done/Undo"),
        Binding("x", "delete_task", "Delete"),
        Binding("u", "undo", "Undo History"),
        Binding("r", "refresh", "Refresh"),
        Binding("slash", "focus_search", "Search"),
    ]

    def __init__(self, dal: DAL):
        super().__init__()
        self.dal = dal
        self.current_workspace_id: Optional[int] = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Vertical(id="sidebar"):
                yield Label("WORKSPACES", classes="header")
                yield ListView(id="workspace-list")
            with Vertical(id="main-container"):
                yield Input(placeholder="Search tasks... ( / )", id="search-input")
                with ContentSwitcher(initial="task-list-view"):
                    yield ListView(id="task-list-view")
        yield Footer()

    async def on_mount(self) -> None:
        await self.refresh_workspaces()
        await self.refresh_tasks()
        self.query_one("#task-list-view").focus()

    async def refresh_workspaces(self) -> None:
        ws_list = self.query_one("#workspace-list", ListView)
        await ws_list.clear()
        
        items = [WorkspaceItem(None)] # "All Workspaces"
        for ws in self.dal.list_workspaces():
            items.append(WorkspaceItem(ws))
        
        ws_list.extend(items)

    async def refresh_tasks(self, query: str = None) -> None:
        task_list = self.query_one("#task-list-view", ListView)
        await task_list.clear()
        
        if query:
            tasks = self.dal.search_tasks(query)
        else:
            tasks = self.dal.list_tasks(workspace_id=self.current_workspace_id, all_tasks=True)
            
        if not tasks:
            task_list.append(ListItem(Label("No tasks found.")))
            return

        items = [TaskItem(task) for task in tasks]
        task_list.extend(items)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        if event.list_view.id == "workspace-list":
            item = event.item
            if isinstance(item, WorkspaceItem):
                self.current_workspace_id = item.workspace_data.id if item.workspace_data else None
                self.run_worker(self.refresh_tasks())
        elif event.list_view.id == "task-list-view":
            self.action_toggle_complete()

    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "search-input":
            self.run_worker(self.refresh_tasks(event.value))

    def action_focus_search(self) -> None:
        self.query_one("#search-input").focus()

    def action_add_task(self) -> None:
        async def check_result(result):
            if result:
                ws_name = result.pop("workspace_name")
                if ws_name:
                    result["workspace_id"] = self.dal.get_or_create_workspace(ws_name).id
                
                task = Task(**result)
                self.dal.create_task(task)
                await self.refresh_tasks()
                await self.refresh_workspaces()
        
        ws_name = ""
        if self.current_workspace_id:
            ws = self.dal.get_workspace(self.current_workspace_id)
            if ws:
                ws_name = ws.name
                
        self.push_screen(TaskModal(workspace_name=ws_name, title="Add New Task"), check_result)

    def action_edit_task(self) -> None:
        task_list = self.query_one("#task-list-view", ListView)
        selected_item = task_list.highlighted_child
        if isinstance(selected_item, TaskItem):
            async def check_result(result):
                if result:
                    ws_name = result.pop("workspace_name")
                    if ws_name:
                        result["workspace_id"] = self.dal.get_or_create_workspace(ws_name).id
                    else:
                        result["workspace_id"] = None
                    
                    self.dal.update_task(selected_item.task_data.id, **result)
                    await self.refresh_tasks()
                    await self.refresh_workspaces()
            
            task = selected_item.task_data
            ws_name = ""
            if task.workspace_id:
                ws = self.dal.get_workspace(task.workspace_id)
                if ws:
                    ws_name = ws.name
            
            modal = TaskModal(task_data=task, workspace_name=ws_name, title="Edit Task")
            self.push_screen(modal, check_result)

    def action_toggle_complete(self) -> None:
        task_list = self.query_one("#task-list-view", ListView)
        selected_item = task_list.highlighted_child
        if isinstance(selected_item, TaskItem):
            task = selected_item.task_data
            new_status = "completed" if task.status != "completed" else "pending"
            completed_at = datetime.now() if new_status == "completed" else None
            self.dal.update_task(task.id, status=new_status, completed_at=completed_at)
            self.run_worker(self.refresh_tasks())

    def action_delete_task(self) -> None:
        task_list = self.query_one("#task-list-view", ListView)
        selected_item = task_list.highlighted_child
        if isinstance(selected_item, TaskItem):
            self.dal.delete_task(selected_item.task_data.id)
            self.run_worker(self.refresh_tasks())

    async def action_undo(self) -> None:
        if self.dal.undo():
            await self.refresh_tasks()
            await self.refresh_workspaces()
            self.notify("Action undone")
        else:
            self.notify("Nothing to undo", severity="warning")

    async def action_refresh(self) -> None:
        await self.refresh_tasks()
        await self.refresh_workspaces()

if __name__ == "__main__":
    db_path = get_default_db_path()
    db = Database(db_path)
    dal = DAL(db)
    app = SelvedgeApp(dal)
    app.run()
