"""Session management — create, read, write sessions."""
import uuid
import json
import time
from pathlib import Path

SESSIONS_DIR = Path("sessions")


def create_session() -> str:
    session_id = str(uuid.uuid4())
    session_dir = SESSIONS_DIR / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    (session_dir / "signals").mkdir(exist_ok=True)

    meta = {
        "id": session_id,
        "created_at": time.time(),
        "status": "active",
    }
    (session_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    return session_id


def get_session_dir(session_id: str) -> Path:
    return SESSIONS_DIR / session_id


def session_exists(session_id: str) -> bool:
    return (SESSIONS_DIR / session_id / "meta.json").exists()


def read_context(session_id: str) -> str:
    """Read context.md injected by user/operator."""
    ctx_file = SESSIONS_DIR / session_id / "context.md"
    if ctx_file.exists():
        return ctx_file.read_text(encoding="utf-8")
    return ""


def write_context(session_id: str, content: str) -> None:
    session_dir = SESSIONS_DIR / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    (session_dir / "context.md").write_text(content, encoding="utf-8")


def list_sessions() -> list[dict]:
    if not SESSIONS_DIR.exists():
        return []
    sessions = []
    for meta_file in sorted(SESSIONS_DIR.glob("*/meta.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            sessions.append(json.loads(meta_file.read_text()))
        except Exception:
            pass
    return sessions


def delete_session(session_id: str) -> bool:
    """Delete a session directory and all its contents."""
    import shutil
    session_dir = SESSIONS_DIR / session_id
    if not session_dir.exists():
        return False
    shutil.rmtree(session_dir)
    return True


def check_signal(session_id: str, signal_name: str) -> str | None:
    """Check for a signal file (e.g. 'pause', 'inject-<timestamp>')."""
    signals_dir = SESSIONS_DIR / session_id / "signals"
    for f in signals_dir.glob(f"{signal_name}*"):
        return f.read_text(encoding="utf-8") if f.stat().st_size > 0 else ""
    return None
