"""MCP Skills loader backed by the official MCP Python SDK."""
import asyncio
import json
import os
import re
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

_MCP_SERVERS: dict[str, dict] = {}
_PLACEHOLDER = re.compile(r"\$\{([A-Z0-9_]+)(?::-(.*?))?\}")


def _expand(value: str) -> str:
    """Expand both $VAR and ${VAR:-default} configuration syntax."""
    def replace(match: re.Match) -> str:
        name, default = match.group(1), match.group(2) or ""
        return os.environ.get(name, default)

    return os.path.expandvars(_PLACEHOLDER.sub(replace, value))


def load_mcp_config(config_path: str = "config/skills.json") -> None:
    """Load MCP servers from skills.json."""
    path = Path(config_path)
    if not path.exists():
        return

    config = json.loads(path.read_text(encoding="utf-8"))
    _MCP_SERVERS.update(config.get("mcpServers", {}))


@asynccontextmanager
async def open_mcp_session(server_config: dict) -> AsyncIterator[ClientSession]:
    """Open and initialize a stdio MCP client session."""
    command = _expand(server_config["command"])
    command_args = [_expand(str(arg)) for arg in server_config.get("args", [])]
    environment = os.environ.copy()
    environment.update({key: _expand(str(value)) for key, value in server_config.get("env", {}).items()})
    params = StdioServerParameters(command=command, args=command_args, env=environment)

    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            yield session


def _format_tool_result(result: Any) -> str:
    structured = getattr(result, "structuredContent", None)
    if structured is not None:
        return json.dumps(structured, ensure_ascii=False)

    parts: list[str] = []
    for block in getattr(result, "content", []):
        text = getattr(block, "text", None)
        if text is not None:
            parts.append(text)
        else:
            parts.append(str(block))
    return "\n".join(parts)


async def call_mcp_tool(server_name: str, tool_name: str, args: dict[str, Any]) -> str:
    """Discover and execute an MCP tool through an initialized SDK session."""
    if server_name not in _MCP_SERVERS:
        return f"[MCP错误] 未知服务: {server_name}"

    try:
        async with open_mcp_session(_MCP_SERVERS[server_name]) as session:
            await asyncio.wait_for(session.initialize(), timeout=30)
            discovered = await asyncio.wait_for(session.list_tools(), timeout=30)
            available = {tool.name for tool in discovered.tools}
            if tool_name not in available:
                return f"[MCP错误] 服务 {server_name} 未提供工具: {tool_name}"

            result = await asyncio.wait_for(
                session.call_tool(tool_name, arguments=args),
                timeout=30,
            )
            rendered = _format_tool_result(result)
            if getattr(result, "isError", False):
                return f"[MCP错误] {rendered}"
            return rendered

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
