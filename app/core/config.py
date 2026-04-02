"""Config — load .env + swarm.json, produce AgentConfig objects."""
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

_SWARM_JSON = Path("config/swarm.json")
_PLACEHOLDER = re.compile(r"\$\{([A-Z0-9_]+)(?::-(.*?))?\}")


def _resolve(value: str) -> str:
    """Expand ${VAR:-default} placeholders using os.environ."""
    def replace(m: re.Match) -> str:
        var, default = m.group(1), m.group(2) or ""
        return os.environ.get(var, default)
    return _PLACEHOLDER.sub(replace, value)


def _deep_resolve(obj):
    if isinstance(obj, str):
        return _resolve(obj)
    if isinstance(obj, dict):
        return {k: _deep_resolve(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_deep_resolve(i) for i in obj]
    return obj


@dataclass
class AgentConfig:
    id: str
    name: str
    workspace: Path
    model_id: str
    base_url: str
    api_key: str
    allowed_tools: list[str] = field(default_factory=list)
    emoji: str = "🤖"


def _load_swarm() -> dict:
    raw = _SWARM_JSON.read_text(encoding="utf-8")
    return _deep_resolve(json.loads(raw))


def get_all_agent_configs() -> dict[str, AgentConfig]:
    swarm = _load_swarm()
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    api_key = os.environ.get("OPENAI_API_KEY", "")

    configs: dict[str, AgentConfig] = {}
    for agent in swarm.get("agents", {}).get("list", []):
        agent_id = agent["id"]
        model_id = agent.get("model", {}).get("id", os.environ.get("DEFAULT_MODEL", "gpt-4o"))
        workspace = Path(agent.get("workspace", f"src/{agent_id}"))
        allowed_tools = agent.get("tools", {}).get("allow", [])
        emoji = agent.get("identity", {}).get("emoji", "🤖")

        configs[agent_id] = AgentConfig(
            id=agent_id,
            name=agent.get("name", agent_id),
            workspace=workspace,
            model_id=model_id,
            base_url=base_url,
            api_key=api_key,
            allowed_tools=allowed_tools,
            emoji=emoji,
        )
    return configs


_configs: dict[str, AgentConfig] | None = None


def get_agent_config(agent_id: str) -> AgentConfig:
    global _configs
    if _configs is None:
        _configs = get_all_agent_configs()
    if agent_id not in _configs:
        raise ValueError(f"Unknown agent: {agent_id}")
    return _configs[agent_id]


def get_default_agent_id() -> str:
    swarm = _load_swarm()
    for agent in swarm.get("agents", {}).get("list", []):
        if agent.get("default"):
            return agent["id"]
    return "supervisor"
