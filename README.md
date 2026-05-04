# TaskFlow

A lightweight task manager with core logic, CLI helpers, and API handlers.
Includes AI-powered priority suggestion with provider fallback.

## Quick Start (60 seconds)

```bash
pip install -r requirements.txt
printf 'GROQ_API_KEY="your_groq_key_here"\n' > .env
python demo.py
PYTHONPATH=. pytest tests/ -v
```

Notes:
- You only need one key in `.env` (`GROQ_API_KEY`, `OPENAI_API_KEY`, or `GEMINI_API_KEY`).
- Tests mock AI calls, so they run without API keys.

## Project structure

```
.
├── core/
│   ├── task_manager.py    # Core business logic
│   └── ai_suggester.py    # AI provider chain (Groq -> OpenAI -> Gemini)
├── api/
│   └── routes.py          # API handler functions
├── cli/
│   └── commands.py        # CLI command functions
├── tests/
│   └── test_task_manager.py
├── demo.py                # Run to see AI suggestion flow
├── requirements.txt
└── fix_ssl_mac.sh         # Optional SSL fix helper for macOS Python
```

## create_task quick usage

`create_task(title, priority="medium", tags=None, ai_suggest=False)`

```python
from core.task_manager import create_task

# Manual priority (default behavior)
task = create_task("Fix login bug", priority="high", tags=["auth", "bug"])

# AI-suggested priority
task = create_task("Fix login bug", ai_suggest=True)
```

When `ai_suggest=True`, `priority` is ignored and TaskFlow asks the AI suggester for a priority.

## API handler usage

The API layer exposes handler functions in `api/routes.py`.

```python
from api.routes import handle_create_task, handle_update_status, handle_list_tasks

# Create
resp, code = handle_create_task({
    "title": "Fix login bug",
    "priority": "high",
    "tags": ["auth", "bug"],
})

# Update status
task = resp["task"]
resp, code = handle_update_status(task, "in_progress")

# List with filters
tasks = [task]
resp, code = handle_list_tasks(tasks, {"status": "in_progress"})
```

## CLI command usage

The CLI layer exposes command functions in `cli/commands.py`.

```python
from cli.commands import cmd_add, cmd_list, cmd_summary

tasks = []

# Add task with manual priority
task = cmd_add({"title": "Write docs", "priority": "medium", "tags": ["docs"]})
if task:
    tasks.append(task)

# Add task with AI suggestion
task = cmd_add({"title": "Fix production outage", "ai_suggest": True})
if task:
    tasks.append(task)

# List and summarize
cmd_list(tasks, {"status": "todo"})
cmd_summary(tasks)
```

## AI provider fallback

The suggester tries providers in this order:

1. Groq (`llama-3.1-8b-instant`)
2. OpenAI (`gpt-4.1-mini`)
3. Gemini Flash
4. Fallback to `"medium"` if all providers fail

You can set one key or multiple keys; if one provider fails, TaskFlow tries the next.

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` in the project root and set at least one key:

```bash
GROQ_API_KEY="your_groq_key_here"
OPENAI_API_KEY="your_openai_key_here"
GEMINI_API_KEY="your_gemini_key_here"
```

## Run demo

```bash
python demo.py
```

## Run tests

AI calls are mocked in tests, so no API key is required.

```bash
PYTHONPATH=. pytest tests/ -v
```

## macOS SSL note

If HTTPS requests fail with SSL certificate errors, run:

```bash
bash fix_ssl_mac.sh
```
