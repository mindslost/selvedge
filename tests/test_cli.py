import pytest
from typer.testing import CliRunner
from selvedge.cli import app
from selvedge.db import Database
import os
import tempfile
from unittest.mock import patch

runner = CliRunner()

@pytest.fixture
def temp_db():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    db = Database(path)
    # We need to make sure get_default_db_path returns this path
    with patch("selvedge.cli.get_default_db_path", return_value=path):
        yield path
    os.unlink(path)

def test_version():
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "Selvedge version 0.1.0" in result.stdout

def test_add_task(temp_db):
    with patch("selvedge.cli.get_default_db_path", return_value=temp_db):
        result = runner.invoke(app, ["add", "Test Task", "--workspace", "work", "--tag", "tag1"])
        assert result.exit_code == 0
        assert "Task added with ID:" in result.stdout

def test_list_tasks(temp_db):
    with patch("selvedge.cli.get_default_db_path", return_value=temp_db):
        runner.invoke(app, ["add", "Task 1"])
        runner.invoke(app, ["add", "Task 2"])
        result = runner.invoke(app, ["list"])
        assert result.exit_code == 0
        assert "Task 1" in result.stdout
        assert "Task 2" in result.stdout

def test_do_task(temp_db):
    with patch("selvedge.cli.get_default_db_path", return_value=temp_db):
        add_result = runner.invoke(app, ["add", "To Do"])
        # Extract ID from "Task added with ID: <ID>"
        task_id = add_result.stdout.split("ID: ")[1].strip()
        
        do_result = runner.invoke(app, ["do", task_id])
        assert do_result.exit_code == 0
        assert f"Task {task_id} marked as completed." in do_result.stdout
        
        list_result = runner.invoke(app, ["list", "--all"])
        assert "completed" in list_result.stdout

def test_undo(temp_db):
    with patch("selvedge.cli.get_default_db_path", return_value=temp_db):
        add_result = runner.invoke(app, ["add", "Undo Me"])
        task_id = add_result.stdout.split("ID: ")[1].strip()
        
        runner.invoke(app, ["undo"])
        list_result = runner.invoke(app, ["list"])
        assert task_id not in list_result.stdout

def test_search(temp_db):
    with patch("selvedge.cli.get_default_db_path", return_value=temp_db):
        runner.invoke(app, ["add", "Find me"])
        runner.invoke(app, ["add", "Ignore me"])
        
        result = runner.invoke(app, ["search", "Find"])
        assert result.exit_code == 0
        assert "Find me" in result.stdout
        assert "Ignore me" not in result.stdout

def test_edit_task(temp_db):
    with patch("selvedge.cli.get_default_db_path", return_value=temp_db):
        add_result = runner.invoke(app, ["add", "Old Title"])
        task_id = add_result.stdout.split("ID: ")[1].strip()
        
        edit_result = runner.invoke(app, ["edit", task_id, "--title", "New Title"])
        assert edit_result.exit_code == 0
        assert f"Task {task_id} updated." in edit_result.stdout
        
        list_result = runner.invoke(app, ["list"])
        assert "New Title" in list_result.stdout
