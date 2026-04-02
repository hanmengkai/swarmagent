"""Session history — append-only JSONL event log per session."""
import json
import time
from pathlib import Path

from app.session.manager import SESSIONS_DIR, session_exists, create_session


def _history_file(session_id: str) -> Path:
    return SESSIONS_DIR / session_id / "history.jsonl"


def append_event(session_id: str, event: dict) -> None:
    if not session_exists(session_id):
        create_session()
    event.setdefault("ts", time.time())
    with _history_file(session_id).open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


def load_events(session_id: str) -> list[dict]:
    hf = _history_file(session_id)
    if not hf.exists():
        return []
    events = []
    for line in hf.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return events


def to_messages(session_id: str) -> list[dict]:
    """Convert history events to OpenAI messages list (user/assistant only)."""
    messages = []
    for event in load_events(session_id):
        role = event.get("role")
        content = event.get("content", "")
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})
    return messages
