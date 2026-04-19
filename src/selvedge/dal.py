from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import shortuuid
import json
from .db import Database

@dataclass
class Workspace:
    name: str
    id: Optional[int] = None
    theme_color: Optional[str] = None

@dataclass
class Task:
    title: str
    id: str = field(default_factory=lambda: shortuuid.uuid()[:8])
    workspace_id: Optional[int] = None
    description: Optional[str] = None
    status: str = "pending"
    priority: str = "medium"
    due_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    tags: List[str] = field(default_factory=list)

class DAL:
    def __init__(self, db: Database):
        self.db = db

    # Workspace operations
    def create_workspace(self, workspace: Workspace) -> Workspace:
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO workspaces (name, theme_color) VALUES (?, ?)",
                (workspace.name, workspace.theme_color)
            )
            workspace.id = cursor.lastrowid
        return workspace

    def get_workspace(self, workspace_id: int) -> Optional[Workspace]:
        with self.db.get_connection() as conn:
            row = conn.execute("SELECT * FROM workspaces WHERE id = ?", (workspace_id,)).fetchone()
            if row:
                return Workspace(id=row["id"], name=row["name"], theme_color=row["theme_color"])
        return None

    def get_workspace_by_name(self, name: str) -> Optional[Workspace]:
        with self.db.get_connection() as conn:
            row = conn.execute("SELECT * FROM workspaces WHERE name = ?", (name,)).fetchone()
            if row:
                return Workspace(id=row["id"], name=row["name"], theme_color=row["theme_color"])
        return None

    def get_or_create_workspace(self, name: str) -> Workspace:
        ws = self.get_workspace_by_name(name)
        if ws:
            return ws
        return self.create_workspace(Workspace(name=name))

    def list_workspaces(self) -> List[Workspace]:
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT * FROM workspaces").fetchall()
            return [Workspace(id=row["id"], name=row["name"], theme_color=row["theme_color"]) for row in rows]

    # Task operations
    def create_task(self, task: Task) -> Task:
        with self.db.get_connection() as conn:
            conn.execute(
                """INSERT INTO tasks (id, workspace_id, title, description, status, priority, due_date)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (task.id, task.workspace_id, task.title, task.description, task.status, task.priority, self._to_db_date(task.due_date))
            )
            # Log action
            self._log_action(conn, "create", "task", task.id, None, self._serialize_task(task))
            # Handle tags
            for tag_name in task.tags:
                self._add_tag_to_task(conn, task.id, tag_name)
        return task

    def get_task(self, task_id: str) -> Optional[Task]:
        with self.db.get_connection() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if row:
                task = Task(
                    id=row["id"],
                    workspace_id=row["workspace_id"],
                    title=row["title"],
                    description=row["description"],
                    status=row["status"],
                    priority=row["priority"],
                    due_date=self._from_db_date(row["due_date"]),
                    created_at=self._from_db_date(row["created_at"]),
                    completed_at=self._from_db_date(row["completed_at"])
                )
                task.tags = self._get_task_tags(conn, task_id)
                return task
        return None

    def list_tasks(self, workspace_id: Optional[int] = None, status: Optional[str] = None, all_tasks: bool = False) -> List[Task]:
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []
        if workspace_id:
            query += " AND workspace_id = ?"
            params.append(workspace_id)
        if not all_tasks and status:
            query += " AND status = ?"
            params.append(status)
        elif not all_tasks and not status:
            # Default to pending if not specified and not all
            query += " AND status = 'pending'"

        with self.db.get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            tasks = []
            for row in rows:
                task = Task(
                    id=row["id"],
                    workspace_id=row["workspace_id"],
                    title=row["title"],
                    description=row["description"],
                    status=row["status"],
                    priority=row["priority"],
                    due_date=self._from_db_date(row["due_date"]),
                    created_at=self._from_db_date(row["created_at"]),
                    completed_at=self._from_db_date(row["completed_at"])
                )
                task.tags = self._get_task_tags(conn, row["id"])
                tasks.append(task)
            return tasks

    def update_task(self, task_id: str, **updates) -> bool:
        if not updates:
            return False
        
        previous = self.get_task(task_id)
        if not previous:
            return False

        tags = updates.pop("tags", None)

        # Convert datetimes in updates
        db_updates = {k: (self._to_db_date(v) if isinstance(v, datetime) else v) for k, v in updates.items()}

        with self.db.get_connection() as conn:
            if db_updates:
                set_clause = ", ".join([f"{k} = ?" for k in db_updates.keys()])
                params = list(db_updates.values())
                params.append(task_id)
                conn.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", params)
            
            if tags is not None:
                conn.execute("DELETE FROM task_tags WHERE task_id = ?", (task_id,))
                for tag_name in tags:
                    self._add_tag_to_task(conn, task_id, tag_name)

            self._log_action(conn, "update", "task", task_id, self._serialize_task(previous), self._serialize_task(self.get_task(task_id)))
            return True

    def delete_task(self, task_id: str) -> bool:
        previous = self.get_task(task_id)
        if not previous:
            return False

        with self.db.get_connection() as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            if cursor.rowcount > 0:
                self._log_action(conn, "delete", "task", task_id, self._serialize_task(previous), None)
                return True
        return False

    def undo(self) -> bool:
        with self.db.get_connection() as conn:
            last_action = conn.execute("SELECT * FROM action_log ORDER BY id DESC LIMIT 1").fetchone()
            if not last_action:
                return False
            
            action_type = last_action["action_type"]
            entity_type = last_action["entity_type"]
            entity_id = last_action["entity_id"]
            prev_state = json.loads(last_action["previous_state"]) if last_action["previous_state"] else None
            
            if entity_type == "task":
                if action_type == "create":
                    conn.execute("DELETE FROM tasks WHERE id = ?", (entity_id,))
                elif action_type == "update":
                    self._apply_task_state(conn, entity_id, prev_state)
                elif action_type == "delete":
                    self._apply_task_state(conn, entity_id, prev_state, insert=True)
            
            conn.execute("DELETE FROM action_log WHERE id = ?", (last_action["id"],))
            return True

    def search_tasks(self, query: str) -> List[Task]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE id IN (SELECT id FROM tasks_fts WHERE tasks_fts MATCH ?)",
                (query,)
            ).fetchall()
            tasks = []
            for row in rows:
                task = Task(
                    id=row["id"],
                    workspace_id=row["workspace_id"],
                    title=row["title"],
                    description=row["description"],
                    status=row["status"],
                    priority=row["priority"],
                    due_date=self._from_db_date(row["due_date"]),
                    created_at=self._from_db_date(row["created_at"]),
                    completed_at=self._from_db_date(row["completed_at"])
                )
                task.tags = self._get_task_tags(conn, row["id"])
                tasks.append(task)
            return tasks

    # Internal helpers
    def _to_db_date(self, dt: Optional[datetime]) -> Optional[str]:
        if dt:
            return dt.isoformat()
        return None

    def _from_db_date(self, date_str: Optional[str]) -> Optional[datetime]:
        if date_str:
            try:
                return datetime.fromisoformat(date_str)
            except ValueError:
                return None
        return None

    def _log_action(self, conn, action_type: str, entity_type: str, entity_id: str, prev_state: Optional[str], new_state: Optional[str]):
        conn.execute(
            "INSERT INTO action_log (action_type, entity_type, entity_id, previous_state, new_state) VALUES (?, ?, ?, ?, ?)",
            (action_type, entity_type, entity_id, prev_state, new_state)
        )

    def _serialize_task(self, task: Task) -> str:
        data = {
            "id": task.id,
            "workspace_id": task.workspace_id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": self._to_db_date(task.due_date),
            "created_at": self._to_db_date(task.created_at),
            "completed_at": self._to_db_date(task.completed_at),
            "tags": task.tags
        }
        return json.dumps(data)

    def _apply_task_state(self, conn, task_id: str, state: dict, insert: bool = False):
        if insert:
            conn.execute(
                """INSERT INTO tasks (id, workspace_id, title, description, status, priority, due_date, created_at, completed_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (state["id"], state["workspace_id"], state["title"], state["description"], state["status"], state["priority"], state["due_date"], state.get("created_at"), state.get("completed_at"))
            )
        else:
            conn.execute(
                """UPDATE tasks SET workspace_id=?, title=?, description=?, status=?, priority=?, due_date=?, created_at=?, completed_at=?
                   WHERE id = ?""",
                (state["workspace_id"], state["title"], state["description"], state["status"], state["priority"], state["due_date"], state.get("created_at"), state.get("completed_at"), task_id)
            )
        
        # Restore tags
        conn.execute("DELETE FROM task_tags WHERE task_id = ?", (task_id,))
        for tag_name in state.get("tags", []):
            self._add_tag_to_task(conn, task_id, tag_name)
    def _add_tag_to_task(self, conn, task_id: str, tag_name: str):
        conn.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag_name,))
        tag_id = conn.execute("SELECT id FROM tags WHERE name = ?", (tag_name,)).fetchone()["id"]
        conn.execute("INSERT OR IGNORE INTO task_tags (task_id, tag_id) VALUES (?, ?)", (task_id, tag_id))

    def _get_task_tags(self, conn, task_id: str) -> List[str]:
        rows = conn.execute(
            """SELECT t.name FROM tags t
               JOIN task_tags tt ON t.id = tt.tag_id
               WHERE tt.task_id = ?""",
            (task_id,)
        ).fetchall()
        return [row["name"] for row in rows]
