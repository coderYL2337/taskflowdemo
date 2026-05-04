"""
core/ai_suggester.py
 
Suggests a priority level for a task using a chain of AI providers:
  1. Groq (llama-3.1-8b-instant) — fast, generous free tier
  2. OpenAI (gpt-4.1-mini)       — fallback if Groq fails
  3. Gemini Flash                 — last resort
  4. "medium"                     — safe default if all fail
 
API keys are loaded from .env in the project root.
"""
 
import os
import json
import ssl
import time
import urllib.request
import urllib.error
from pathlib import Path
 
try:
    import certifi
    _SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _SSL_CONTEXT = None
 
 
def _load_env():
    """Load .env file from project root into os.environ."""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        print(f"[ai_suggester] WARNING: .env not found at {env_path}")
        return
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip("'\"")
            if key and key not in os.environ:
                os.environ[key] = value
 
 
_load_env()
 
VALID_PRIORITIES = ["low", "medium", "high"]
 
PROMPT_TEMPLATE = """You are a software project manager assistant.
 
Given a task title, respond with ONLY a JSON object in this exact format:
{{"priority": "low"}} or {{"priority": "medium"}} or {{"priority": "high"}}
 
Rules:
- high: urgent, blocking, security issues, production bugs, deadlines
- medium: normal features, non-urgent bugs, improvements
- low: typos, minor cleanup, nice-to-haves, documentation tweaks
 
Task title: "{title}"
 
Respond with JSON only. No explanation."""
 
 
def _parse_priority(text: str) -> str:
    """Extract and validate priority from a JSON response string."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    result = json.loads(text)
    priority = result.get("priority", "medium").lower()
    return priority if priority in VALID_PRIORITIES else "medium"
 
 
def _post(url: str, headers: dict, body: dict) -> str:
    """Make a POST request and return the raw response text."""
    payload = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10, context=_SSL_CONTEXT) as resp:
            return resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        # Read error body for better debugging
        error_body = e.read().decode("utf-8") if e.fp else ""
        raise urllib.error.HTTPError(
            e.url, e.code, f"{e.reason} | {error_body[:200]}", e.headers, None
        )
 
 
# ---------------------------------------------------------------------------
# Provider functions
# ---------------------------------------------------------------------------
 
def _try_groq(task_title: str) -> str:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "your_groq_key_here":
        raise ValueError("GROQ_API_KEY not set in .env")
 
    body = {
        "model": "llama-3.1-8b-instant",
        "messages": [{"role": "user", "content": PROMPT_TEMPLATE.format(title=task_title)}],
        "temperature": 0.1,
        "max_tokens": 50,
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "TaskFlow/1.0",
    }
    raw = _post("https://api.groq.com/openai/v1/chat/completions", headers, body)
    data = json.loads(raw)
    text = data["choices"][0]["message"]["content"]
    return _parse_priority(text)
 
 
def _try_openai(task_title: str) -> str:
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key or api_key == "your_openai_key_here":
        raise ValueError("OPENAI_API_KEY not set in .env")
 
    body = {
        "model": "gpt-4.1-mini",
        "messages": [{"role": "user", "content": PROMPT_TEMPLATE.format(title=task_title)}],
        "temperature": 0.1,
        "max_tokens": 50,
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "TaskFlow/1.0",
    }
    raw = _post("https://api.openai.com/v1/chat/completions", headers, body)
    data = json.loads(raw)
    text = data["choices"][0]["message"]["content"]
    return _parse_priority(text)
 
 
def _try_gemini(task_title: str) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_key_here":
        raise ValueError("GEMINI_API_KEY not set in .env")
 
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.0-flash:generateContent?key={api_key}"
    )
    body = {
        "contents": [{"parts": [{"text": PROMPT_TEMPLATE.format(title=task_title)}]}],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 50},
    }
    headers = {"Content-Type": "application/json", "User-Agent": "TaskFlow/1.0"}
    raw = _post(url, headers, body)
    data = json.loads(raw)
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    return _parse_priority(text)
 
 
# ---------------------------------------------------------------------------
# Public function
# ---------------------------------------------------------------------------
 
def suggest_priority(task_title: str, api_key: str = None) -> str:
    """
    Suggest a priority for a task using a chain of AI providers.
 
    Tries in order:
      1. Groq  (llama-3.1-8b-instant)
      2. OpenAI (gpt-4.1-mini)
      3. Gemini Flash
      4. Returns 'medium' if all fail
 
    Args:
        task_title (str): The task title to evaluate.
        api_key (str): Unused — kept for backward compatibility.
 
    Returns:
        str: One of 'low', 'medium', or 'high'.
    """
    providers = [
        ("Groq (llama-3.1-8b-instant)", _try_groq),
        ("OpenAI (gpt-4.1-mini)",        _try_openai),
        ("Gemini Flash",                  _try_gemini),
    ]
 
    for name, fn in providers:
        try:
            priority = fn(task_title)
            print(f"[ai_suggester] Used {name}")
            return priority
        except ValueError as e:
            print(f"[ai_suggester] Skipping {name}: {e}")
        except urllib.error.HTTPError as e:
            print(f"[ai_suggester] {name} HTTP {e.code}: {e.msg[:150]}")
            print(f"[ai_suggester] Trying next provider...")
        except Exception as e:
            print(f"[ai_suggester] {name} error: {e}")
            print(f"[ai_suggester] Trying next provider...")
 
    print("[ai_suggester] All providers failed. Defaulting to 'medium'.")
    return "medium"
