# TaskFlow

A lightweight task management tool with a CLI and REST API.
Features AI-powered priority suggestion via Gemini Flash.

## Project structure

```
taskflow/
├── core/
│   ├── task_manager.py    ← core business logic (the file to explore)
│   └── ai_suggester.py    ← Gemini Flash integration (the AI feature)
├── api/
│   └── routes.py          ← REST API layer (caller #1)
├── cli/
│   └── commands.py        ← command-line interface (caller #2)
├── tests/
│   └── test_task_manager.py
└── demo.py                ← run this to see AI in action
```

## The AI feature

`create_task()` accepts an `ai_suggest=True` flag. When set,
instead of requiring a manual priority, it sends the task title
to Gemini Flash and gets back a suggested priority level.

```python
# Manual priority (original behavior — unchanged)
task = create_task("Fix login bug", priority="high")

# AI-suggested priority (new feature)
task = create_task("Fix login bug", ai_suggest=True)
# [AI] Asking Gemini Flash to suggest priority for: 'Fix login bug'
# [AI] Suggested priority: high
```

## Setup

```bash
pip install pytest
export GEMINI_API_KEY="your_key_here"
```

## Run the AI demo

```bash
python demo.py
```

## Run tests (no API key needed — AI calls are mocked)

```bash
PYTHONPATH=. pytest tests/ -v
```
