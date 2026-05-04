"""
cli/commands.py

Command-line interface for the TaskFlow app.
Calls core/task_manager.py directly.
"""

from core.task_manager import create_task, filter_tasks, summarize_tasks


def cmd_add(args):
    """
    CLI command: taskflow add "Fix login bug" --priority high --tags bug,auth
                 taskflow add "Fix login bug" --ai

    args dict keys:
        - title (str)
        - priority (str, optional)
        - tags (list, optional)
        - ai_suggest (bool, optional) -- uses Gemini Flash to suggest priority
    """
    try:
        task = create_task(
            title=args.get("title", ""),
            priority=args.get("priority", "medium"),
            tags=args.get("tags", []),
            ai_suggest=args.get("ai_suggest", False),
        )
        ai_label = " [AI-suggested]" if task.get("ai_suggested") else ""
        print(f"[+] Task created: '{task['title']}' [{task['priority']}]{ai_label}")
        return task

    except ValueError as e:
        print(f"[!] Error: {e}")
        return None


def cmd_list(tasks, args):
    """
    CLI command: taskflow list --status todo --priority high
    """
    filtered = filter_tasks(
        tasks,
        status=args.get("status"),
        priority=args.get("priority"),
    )

    if not filtered:
        print("No tasks found.")
        return

    for task in filtered:
        tag_str = ", ".join(task["tags"]) if task["tags"] else "none"
        ai_label = " [AI]" if task.get("ai_suggested") else ""
        print(f"  [{task['status']}] {task['title']} ({task['priority']}){ai_label} tags: {tag_str}")


def cmd_summary(tasks):
    """
    CLI command: taskflow summary
    """
    summary = summarize_tasks(tasks)
    print("=== Task Summary ===")
    for status, count in summary.items():
        print(f"  {status}: {count}")
