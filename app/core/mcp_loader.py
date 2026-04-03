"""MCP Skills Loader — load and execute MCP servers as tools."""
import json
import asyncio
import subprocess
from pathlib import Path
from typing import Any

_MCP_SERVERS: dict[str, dict] = {}


def load_mcp_config(config_path: str = "config/skills.json") -> None:
    """Load MCP servers from skills.json."""
    path = Path(config_path)
    if not path.exists():
        return

    config = json.loads(path.read_text(encoding="utf-8"))
    _MCP_SERVERS.update(config.get("mcpServers", {}))


async def call_mcp_tool(server_name: str, tool_name: str, args: dict[str, Any]) -> str:
    """Execute an MCP tool via subprocess."""
    if server_name not in _MCP_SERVERS:
        return f"[MCP错误] 未知服务: {server_name}"

    server_config = _MCP_SERVERS[server_name]
    command = server_config["command"]
    cmd_args = server_config.get("args", [])
    env = server_config.get("env", {})

    # Expand env variables
    import os
    expanded_env = os.environ.copy()
    for k, v in env.items():
        expanded_env[k] = os.path.expandvars(v)

    # Build request payload
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": f"tools/{tool_name}",
        "params": args,
    }

    try:
        proc = await asyncio.create_subprocess_exec(
            command,
            *cmd_args,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=expanded_env,
        )

        stdout, stderr = await asyncio.wait_for(
            proc.communicate(json.dumps(request).encode()),
            timeout=30,
        )

        if proc.returncode != 0:
            return f"[MCP错误] {stderr.decode()}"

        response = json.loads(stdout.decode())
        if "error" in response:
            return f"[MCP错误] {response['error']}"

        return json.dumps(response.get("result", {}), ensure_ascii=False)

    except asyncio.TimeoutError:
        return "[MCP错误] 执行超时"
    except Exception as e:
        return f"[MCP错误] {str(e)}"


def get_mcp_tools_for_agent(agent_id: str) -> list[str]:
    """Get list of MCP tools available to an agent based on scope."""
    tools = []
    for name, config in _MCP_SERVERS.items():
        scope = config.get("scope", "global")
        if scope == "global" or (isinstance(scope, list) and agent_id in scope):
            tools.append(name)
    return tools


# Auto-load on import
load_mcp_config()
