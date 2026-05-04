"""
tests/test_task_manager.py

Tests for core/task_manager.py

These tests define the expected behavior of each function.
If your changes break any of these, something that currently
works in the app will stop working.
"""

import pytest
from unittest.mock import patch
from core.task_manager import (
    create_task,
    update_task_status,
    filter_tasks,
    summarize_tasks,
)


# --- create_task (manual priority) ---

class TestCreateTask:

    def test_creates_task_with_defaults(self):
        task = create_task("Write tests")
        assert task["title"] == "Write tests"
        assert task["priority"] == "medium"
        assert task["status"] == "todo"
        assert task["tags"] == []
        assert task["ai_suggested"] == False

    def test_creates_task_with_priority(self):
        task = create_task("Fix login bug", priority="high")
        assert task["priority"] == "high"

    def test_creates_task_with_tags(self):
        task = create_task("Update docs", tags=["docs", "cleanup"])
        assert task["tags"] == ["docs", "cleanup"]

    def test_strips_whitespace_from_title(self):
        task = create_task("  Fix bug  ")
        assert task["title"] == "Fix bug"

    def test_raises_on_empty_title(self):
        with pytest.raises(ValueError, match="cannot be empty"):
            create_task("")

    def test_raises_on_whitespace_title(self):
        with pytest.raises(ValueError):
            create_task("   ")

    def test_raises_on_invalid_priority(self):
        with pytest.raises(ValueError, match="Priority must be one of"):
            create_task("Some task", priority="urgent")


# --- create_task (AI-suggested priority) ---

class TestCreateTaskWithAI:

    @patch("core.task_manager.suggest_priority", return_value="high")
    def test_ai_suggest_uses_gemini_result(self, mock_suggest):
        task = create_task("Fix critical auth failure", ai_suggest=True)
        assert task["priority"] == "high"
        assert task["ai_suggested"] == True
        mock_suggest.assert_called_once_with("Fix critical auth failure")

    @patch("core.task_manager.suggest_priority", return_value="low")
    def test_ai_suggest_low_priority(self, mock_suggest):
        task = create_task("Fix README typo", ai_suggest=True)
        assert task["priority"] == "low"
        assert task["ai_suggested"] == True

    @patch("core.task_manager.suggest_priority", return_value="medium")
    def test_ai_suggest_ignores_manual_priority_arg(self, mock_suggest):
        # Even if priority="high" is passed, ai_suggest overrides it
        task = create_task("Some task", priority="high", ai_suggest=True)
        assert task["priority"] == "medium"
        assert task["ai_suggested"] == True

    @patch("core.task_manager.suggest_priority", return_value="medium")
    def test_ai_suggest_still_raises_on_empty_title(self, mock_suggest):
        with pytest.raises(ValueError, match="cannot be empty"):
            create_task("", ai_suggest=True)
        mock_suggest.assert_not_called()


# --- update_task_status ---

class TestUpdateTaskStatus:

    def test_updates_status_to_in_progress(self):
        task = create_task("Review PR")
        updated = update_task_status(task, "in_progress")
        assert updated["status"] == "in_progress"

    def test_updates_status_to_done(self):
        task = create_task("Deploy fix")
        update_task_status(task, "in_progress")
        updated = update_task_status(task, "done")
        assert updated["status"] == "done"

    def test_raises_on_invalid_status(self):
        task = create_task("Some task")
        with pytest.raises(ValueError, match="Status must be one of"):
            update_task_status(task, "completed")


# --- filter_tasks ---

class TestFilterTasks:

    def setup_method(self):
        self.tasks = [
            create_task("Task A", priority="high"),
            create_task("Task B", priority="low"),
            create_task("Task C", priority="high"),
        ]
        update_task_status(self.tasks[1], "done")

    def test_filter_by_status(self):
        result = filter_tasks(self.tasks, status="todo")
        assert len(result) == 2

    def test_filter_by_priority(self):
        result = filter_tasks(self.tasks, priority="high")
        assert len(result) == 2

    def test_filter_by_status_and_priority(self):
        result = filter_tasks(self.tasks, status="todo", priority="high")
        assert len(result) == 2

    def test_returns_empty_list_when_no_match(self):
        result = filter_tasks(self.tasks, status="in_progress")
        assert result == []

    def test_returns_all_when_no_filters(self):
        result = filter_tasks(self.tasks)
        assert len(result) == 3


# --- summarize_tasks ---

class TestSummarizeTasks:

    def test_summary_counts_by_status(self):
        tasks = [
            create_task("A"),
            create_task("B"),
            create_task("C"),
        ]
        update_task_status(tasks[0], "done")
        update_task_status(tasks[1], "in_progress")

        summary = summarize_tasks(tasks)
        assert summary["done"] == 1
        assert summary["in_progress"] == 1
        assert summary["todo"] == 1

    def test_summary_returns_zero_for_empty_statuses(self):
        tasks = [create_task("Only task")]
        summary = summarize_tasks(tasks)
        assert summary["done"] == 0
        assert summary["in_progress"] == 0
