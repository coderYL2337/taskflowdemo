"""
api/routes.py

REST API layer for the TaskFlow app.
Calls core/task_manager.py to handle business logic.
"""

from core.task_manager import create_task, update_task_status, filter_tasks, summarize_tasks


def handle_create_task(request_body):
    """
    Handle POST /tasks

    Expected request_body keys:
        - title (str, required)
        - priority (str, optional)
        - tags (list, optional)

    Returns:
        tuple: (response_dict, status_code)
    """
    try:
        task = create_task(
            title=request_body.get("title", ""),
            priority=request_body.get("priority", "medium"),
            tags=request_body.get("tags", []),
        )
        return {"task": task, "message": "Task created successfully."}, 201

    except ValueError as e:
        return {"error": str(e)}, 400


def handle_update_status(task, new_status):
    """
    Handle PATCH /tasks/:id/status
    """
    try:
        updated = update_task_status(task, new_status)
        return {"task": updated, "message": "Status updated."}, 200

    except ValueError as e:
        return {"error": str(e)}, 400


def handle_list_tasks(tasks, query_params):
    """
    Handle GET /tasks with optional filters.

    query_params keys:
        - status (str, optional)
        - priority (str, optional)
    """
    filtered = filter_tasks(
        tasks,
        status=query_params.get("status"),
        priority=query_params.get("priority"),
    )
    summary = summarize_tasks(tasks)
    return {"tasks": filtered, "summary": summary}, 200
