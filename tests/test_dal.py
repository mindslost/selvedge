import pytest
from selvedge.db import Database
from selvedge.dal import DAL, Workspace, Task

@pytest.fixture
def db():
    return Database(":memory:")

@pytest.fixture
def dal(db):
    return DAL(db)

def test_create_workspace(dal):
    ws = Workspace(name="Test Workspace", theme_color="blue")
    created = dal.create_workspace(ws)
    assert created.id is not None
    assert created.name == "Test Workspace"

def test_create_task(dal):
    ws = dal.create_workspace(Workspace(name="Dev"))
    task = Task(title="Initial Task", workspace_id=ws.id, tags=["test", "urgent"])
    created = dal.create_task(task)
    
    retrieved = dal.get_task(created.id)
    assert retrieved.title == "Initial Task"
    assert "test" in retrieved.tags
    assert "urgent" in retrieved.tags

def test_list_tasks(dal):
    ws = dal.create_workspace(Workspace(name="Dev"))
    dal.create_task(Task(title="Task 1", workspace_id=ws.id))
    dal.create_task(Task(title="Task 2", workspace_id=ws.id))
    
    tasks = dal.list_tasks(workspace_id=ws.id)
    assert len(tasks) == 2

def test_update_task(dal):
    task = dal.create_task(Task(title="Old Title"))
    dal.update_task(task.id, title="New Title", status="completed")
    
    retrieved = dal.get_task(task.id)
    assert retrieved.title == "New Title"
    assert retrieved.status == "completed"

def test_search_tasks(dal):
    dal.create_task(Task(title="Fix the login bug", description="It is broken"))
    dal.create_task(Task(title="Update docs"))
    
    results = dal.search_tasks("login")
    assert len(results) == 1
    assert results[0].title == "Fix the login bug"
    
    results = dal.search_tasks("broken")
    assert len(results) == 1
    assert results[0].title == "Fix the login bug"

def test_delete_task(dal):
    task = dal.create_task(Task(title="To be deleted"))
    assert dal.get_task(task.id) is not None
    
    dal.delete_task(task.id)
    assert dal.get_task(task.id) is None

def test_undo_create(dal):
    task = dal.create_task(Task(title="Undo Me"))
    assert dal.get_task(task.id) is not None
    
    dal.undo()
    assert dal.get_task(task.id) is None

def test_undo_update(dal):
    task = dal.create_task(Task(title="Original"))
    dal.update_task(task.id, title="Changed")
    
    dal.undo()
    retrieved = dal.get_task(task.id)
    assert retrieved.title == "Original"

def test_undo_delete(dal):
    task = dal.create_task(Task(title="Coming Back", tags=["revived"]))
    task_id = task.id
    dal.delete_task(task_id)
    assert dal.get_task(task_id) is None
    
    dal.undo()
    retrieved = dal.get_task(task_id)
    assert retrieved is not None
    assert retrieved.title == "Coming Back"
    assert "revived" in retrieved.tags
