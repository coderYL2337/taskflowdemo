"""
demo.py
 
Run this to see AI-suggested task priorities live.
Uses Groq (llama-3.1-8b-instant) with OpenAI and Gemini as fallbacks.
 
Usage:
    python demo.py
"""
 
import os
import sys
import time
sys.path.insert(0, os.path.dirname(__file__))
 
from core.task_manager import create_task
 
if not any([
    os.environ.get("GROQ_API_KEY"),
    os.environ.get("OPENAI_API_KEY"),
    os.environ.get("GEMINI_API_KEY"),
]):
    print("ERROR: Please add at least one API key to your .env file.")
    print("  GROQ_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY")
    sys.exit(1)
 
print("=" * 55)
print("  TaskFlow — AI Priority Suggester Demo")
print("  Groq > OpenAI > Gemini (fallback chain)")
print("=" * 55)
print()
 
test_tasks = [
    "Fix critical login bug blocking all users in production",
    "Add dark mode support to the dashboard",
    "Fix typo in the welcome email",
]
 
tasks = []
for i, title in enumerate(test_tasks):
    print(f"Task: \"{title}\"")
    task = create_task(title, ai_suggest=True)
    tasks.append(task)
    print()
    if i < len(test_tasks) - 1:
        time.sleep(1)
 
print("=" * 55)
print("  Results")
print("=" * 55)
for task in tasks:
    bar = {"low": "░░░", "medium": "▓▓░", "high": "▓▓▓"}[task["priority"]]
    print(f"  {bar} [{task['priority']:6}]  {task['title'][:45]}")