"""Blackboard — shared artifact store for cross-agent result sharing."""
import json
import time
from pathlib import Path

from app.session.manager import get_session_dir


def _bb_file(session_id: str) -> Path:
    return get_session_dir(session_id) / "blackboard.json"


def read_blackboard(session_id: str) -> dict:
    """Read all artifacts from the blackboard."""
    f = _bb_file(session_id)
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return {}


def write_artifact(session_id: str, key: str, value: str, agent_id: str) -> None:
    """Write an artifact to the blackboard."""
    bb = read_blackboard(session_id)
    bb[key] = {
        "value": value,
        "producer": agent_id,
        "timestamp": time.time(),
    }
    _bb_file(session_id).write_text(
        json.dumps(bb, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def get_subscribed_context(session_id: str, agent_id: str) -> str:
    """
    Return a formatted context string of blackboard artifacts
    that this agent is subscribed to, based on swarm.json subscriptions.
    Returns empty string if nothing relevant exists.
    """
    subscriptions = _load_subscriptions()
    agent_subs = subscriptions.get(agent_id, [])
    if not agent_subs:
        return ""

    bb = read_blackboard(session_id)
    lines: list[str] = []
    for key in agent_subs:
        if key in bb:
            entry = bb[key]
            producer = entry.get("producer", "unknown")
            ts = entry.get("timestamp", 0)
            value = entry.get("value", "")
            lines.append(f"### [{key}] (来自 {producer})\n{value}")

    if not lines:
        return ""
    return "\n\n".join(lines)


def _load_subscriptions() -> dict:
    """Load blackboard subscriptions from swarm.json."""
    try:
        swarm_file = Path("config/swarm.json")
        data = json.loads(swarm_file.read_text(encoding="utf-8"))
        return data.get("blackboard", {}).get("subscriptions", {})
    except Exception:
        return {}


def get_producer_key(agent_id: str) -> str | None:
    """Return the artifact key this agent produces, based on swarm.json."""
    try:
        swarm_file = Path("config/swarm.json")
        data = json.loads(swarm_file.read_text(encoding="utf-8"))
        artifacts = data.get("blackboard", {}).get("artifacts", {})
        for key, cfg in artifacts.items():
            if cfg.get("producer") == agent_id:
                return key
    except Exception:
        pass
    return None
