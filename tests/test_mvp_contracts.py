"""Behavior contracts for the first production-credible SwarmAgent MVP."""
from __future__ import annotations

import asyncio
import json
import time
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace

import jsonschema
import pytest
from fastapi.testclient import TestClient

from app.core.agent import Agent
from app.core import mcp_loader
from app.session import manager
from app.session.signal_handler import SignalHandler
from main import app


class RecordingEmitter:
    """Minimal emitter used to observe tool execution without an SSE consumer."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    async def emit_tool_call(self, agent_id: str, tool_name: str, args: dict) -> None:
        self.calls.append(("call", args["task"]))

    async def emit_tool_result(self, agent_id: str, tool_name: str, result: str) -> None:
        self.calls.append(("result", result))


def test_spawn_tool_calls_run_concurrently() -> None:
    """Two spawn calls from one model turn must overlap instead of serializing."""
    agent = object.__new__(Agent)
    agent.agent_id = "supervisor"
    agent.emitter = RecordingEmitter()

    async def fake_handle(tool_name: str, args: dict) -> str:
        await asyncio.sleep(0.08)
        return args["task"]

    agent.handle_tool_call = fake_handle
    calls = [
        {
            "id": "call-a",
            "function": {
                "name": "spawn_agent",
                "arguments": json.dumps({"agent_id": "researcher", "task": "A"}),
            },
        },
        {
            "id": "call-b",
            "function": {
                "name": "spawn_agent",
                "arguments": json.dumps({"agent_id": "researcher", "task": "B"}),
            },
        },
    ]

    async def run():
        started = time.perf_counter()
        messages = await agent.execute_tool_calls(calls)
        return messages, time.perf_counter() - started

    messages, elapsed = asyncio.run(run())

    assert elapsed < 0.14, f"spawn calls were serialized: {elapsed:.3f}s"
    assert [message["tool_call_id"] for message in messages] == ["call-a", "call-b"]
    assert [message["content"] for message in messages] == ["A", "B"]


def test_mcp_tool_uses_sdk_initialize_discover_and_call(monkeypatch) -> None:
    """MCP calls must use the official client lifecycle and discovered tool names."""
    events: list[object] = []

    class FakeSession:
        async def initialize(self):
            events.append("initialize")

        async def list_tools(self):
            events.append("list_tools")
            return SimpleNamespace(tools=[SimpleNamespace(name="read_file")])

        async def call_tool(self, name: str, arguments: dict):
            events.append(("call_tool", name, arguments))
            return SimpleNamespace(
                content=[SimpleNamespace(type="text", text="file contents")],
                structuredContent=None,
                isError=False,
            )

    @asynccontextmanager
    async def fake_session(server_config: dict):
        events.append(("server", server_config["command"]))
        yield FakeSession()

    monkeypatch.setattr(mcp_loader, "open_mcp_session", fake_session, raising=False)
    monkeypatch.setattr(
        mcp_loader.asyncio,
        "create_subprocess_exec",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("legacy MCP subprocess path used")),
    )

    result = asyncio.run(
        mcp_loader.call_mcp_tool("filesystem", "read_file", {"path": "README.md"})
    )

    assert result == "file contents"
    assert events == [
        ("server", "npx"),
        "initialize",
        "list_tools",
        ("call_tool", "read_file", {"path": "README.md"}),
    ]


def test_required_approval_denies_on_timeout(monkeypatch, tmp_path: Path) -> None:
    """A required approval gate must fail closed when nobody answers."""
    monkeypatch.setattr(manager, "SESSIONS_DIR", tmp_path)
    handler = SignalHandler("session-approval")

    approved = asyncio.run(
        handler.request_approval(
            "high_risk_code",
            "delete files",
            timeout_seconds=0,
            required=True,
        )
    )

    assert approved is False


def test_api_key_protects_stateful_endpoints(monkeypatch) -> None:
    """When configured, the API key protects sessions while health stays public."""
    monkeypatch.setenv("SWARM_API_KEY", "test-secret")

    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/v1/sessions").status_code == 401
        assert client.get(
            "/v1/sessions",
            headers={"X-API-Key": "test-secret"},
        ).status_code == 200


def test_swarm_config_matches_published_schema() -> None:
    """The checked-in example configuration must validate against its own schema."""
    root = Path(__file__).parent.parent
    config = json.loads((root / "config" / "swarm.json").read_text(encoding="utf-8"))
    schema = json.loads((root / "config" / "swarm.schema.json").read_text(encoding="utf-8"))

    jsonschema.validate(config, schema)
