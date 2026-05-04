"""
core/task_manager.py

Central module for managing tasks in the TaskFlow app.
This is the file the student has identified as needing changes.

Recent addition: create_task() now supports ai_suggest=True,
which calls Gemini Flash to automatically suggest a priority
based on the task title.
"""

from core.ai_suggester import suggest_priority

VALID_PRIORITIES = ["low", "medium", "high"]
VALID_STATUSES = ["todo", "in_progress", "done"]


def create_task(title, priority="medium", tags=None, ai_suggest=False):
    """
    Create a new task dictionary.

    Args:
        title (str): The task title. Must be non-empty.
        priority (str): One of 'low', 'medium', 'high'. Defaults to 'medium'.
                        Ignored if ai_suggest=True.
        tags (list): Optional list of string tags.
        ai_suggest (bool): If True, calls Gemini Flash to suggest priority
                           based on the task title. Defaults to False.

    Returns:
        dict: A task object.

    Raises:
        ValueError: If title is empty or priority is invalid.

    Example:
        # Manual priority
        task = create_task("Fix login bug", priority="high")

        # AI-suggested priority
        task = create_task("Fix login bug", ai_suggest=True)
    """
    if not title or not title.strip():
        raise ValueError("Task title cannot be empty.")

    if ai_suggest:
        print(f"[AI] Asking Gemini Flash to suggest priority for: '{title}'")
        priority = suggest_priority(title)
        print(f"[AI] Suggested priority: {priority}")
    else:
        if priority not in VALID_PRIORITIES:
            raise ValueError(f"Priority must be one of {VALID_PRIORITIES}.")

    return {
        "title": title.strip(),
        "priority": priority,
        "status": "todo",
        "tags": tags or [],
        "ai_suggested": ai_suggest,
    }


def update_task_status(task, new_status):
    """
    Update the status of an existing task.

    Args:
        task (dict): A task object created by create_task().
        new_status (str): One of 'todo', 'in_progress', 'done'.

    Returns:
        dict: The updated task object.

    Raises:
        ValueError: If new_status is not valid.
    """
    if new_status not in VALID_STATUSES:
        raise ValueError(f"Status must be one of {VALID_STATUSES}.")

    task["status"] = new_status
    return task


def filter_tasks(tasks, status=None, priority=None):
    """
    Filter a list of tasks by status and/or priority.

    Args:
        tasks (list): List of task dicts.
        status (str): Optional status filter.
        priority (str): Optional priority filter.

    Returns:
        list: Filtered list of tasks.
    """
    result = tasks

    if status:
        result = [t for t in result if t["status"] == status]

    if priority:
        result = [t for t in result if t["priority"] == priority]

    return result


def summarize_tasks(tasks):
    """
    Return a summary count of tasks by status.

    Args:
        tasks (list): List of task dicts.

    Returns:
        dict: Counts keyed by status.
    """
    summary = {s: 0 for s in VALID_STATUSES}
    for task in tasks:
        status = task.get("status", "todo")
        if status in summary:
            summary[status] += 1
    return summary
