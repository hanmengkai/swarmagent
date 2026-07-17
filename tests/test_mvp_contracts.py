"""Behavior contracts for the first production-credible SwarmAgent MVP."""
from __future__ import annotations

import asyncio
import json
import time
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace

import jsonschema
from fastapi.testclient import TestClient

from app.core.agent import Agent
from app.core.config import AgentConfig
from app.core.llm_client import ChatChunk
from app.core.supervisor import SupervisorAgent
from app.core import mcp_loader
from app.session import manager
from app.session.blackboard import read_blackboard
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


def test_session_api_rejects_non_uuid_paths(monkeypatch, tmp_path: Path) -> None:
    """External session identifiers must not be usable as filesystem paths."""
    monkeypatch.delenv("SWARM_API_KEY", raising=False)
    monkeypatch.setattr(manager, "SESSIONS_DIR", tmp_path)

    with TestClient(app) as client:
        response = client.post(
            "/v1/sessions/not-a-uuid/context",
            json={"content": "must not be written"},
        )

    assert response.status_code == 422
    assert not (tmp_path / "not-a-uuid").exists()


def test_web_ui_routes_requests_through_api_key_helper() -> None:
    """The bundled UI must remain usable when SWARM_API_KEY is enabled."""
    root = Path(__file__).parent.parent
    html = (root / "static" / "index.html").read_text(encoding="utf-8")

    assert "function apiFetch" in html
    assert html.count("fetch(") == 1
    assert "X-API-Key" in html


def test_web_ui_sanitizes_rendered_markdown() -> None:
    """Model-produced Markdown must be sanitized before it reaches innerHTML."""
    root = Path(__file__).parent.parent
    html = (root / "static" / "index.html").read_text(encoding="utf-8")

    assert "DOMPurify" in html
    assert "function renderMarkdown" in html
    assert "innerHTML = marked.parse" not in html


def test_research_writer_supervisor_pipeline(monkeypatch, tmp_path: Path) -> None:
    """A deterministic model double proves delegation, blackboard transfer and synthesis."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(manager, "SESSIONS_DIR", tmp_path / "sessions")

    workspaces: dict[str, Path] = {}
    configs: dict[str, AgentConfig] = {}
    for agent_id in ("supervisor", "researcher", "writer"):
        workspace = tmp_path / "src" / agent_id
        workspace.mkdir(parents=True)
        (workspace / "SOUL.md").write_text(f"You are {agent_id}.", encoding="utf-8")
        workspaces[agent_id] = workspace
        configs[agent_id] = AgentConfig(
            id=agent_id,
            name=agent_id,
            workspace=workspace,
            model_id=agent_id,
            base_url="http://unused.invalid",
            api_key="test",
            allowed_tools=["call_agent"] if agent_id == "supervisor" else [],
        )

    class FakeLLMClient:
        supervisor_turn = 0
        writer_received_research = False

        def __init__(self, config: AgentConfig):
            self.agent_id = config.id

        @staticmethod
        def parse_args(arguments_str: str) -> dict:
            return json.loads(arguments_str)

        async def stream_chat(self, messages: list[dict], tools=None):
            if self.agent_id == "researcher":
                yield ChatChunk(type="token", content="verified research")
                yield ChatChunk(type="done")
                return
            if self.agent_id == "writer":
                FakeLLMClient.writer_received_research = "verified research" in messages[0]["content"]
                yield ChatChunk(type="token", content="draft from research")
                yield ChatChunk(type="done")
                return

            FakeLLMClient.supervisor_turn += 1
            if FakeLLMClient.supervisor_turn == 1:
                target, task = "researcher", "research the topic"
            elif FakeLLMClient.supervisor_turn == 2:
                target, task = "writer", "write using the research"
            else:
                yield ChatChunk(type="token", content="final synthesized answer")
                yield ChatChunk(type="done")
                return
            yield ChatChunk(
                type="tool_calls_done",
                tool_calls=[{
                    "id": f"call-{FakeLLMClient.supervisor_turn}",
                    "type": "function",
                    "function": {
                        "name": "call_agent",
                        "arguments": json.dumps({"agent_id": target, "task": task}),
                    },
                }],
            )

    class SilentEmitter:
        async def emit_token(self, *args, **kwargs):
            pass

        async def emit_tool_call(self, *args, **kwargs):
            pass

        async def emit_tool_result(self, *args, **kwargs):
            pass

        async def emit_agent_switch(self, *args, **kwargs):
            pass

        async def emit_error(self, *args, **kwargs):
            pass

    import app.core.agent as agent_module
    import app.core.supervisor as supervisor_module

    monkeypatch.setattr(agent_module, "LLMClient", FakeLLMClient)
    monkeypatch.setattr(supervisor_module, "get_agent_config", configs.__getitem__)
    monkeypatch.setattr(
        agent_module,
        "get_producer_key",
        lambda agent_id: {"researcher": "research_result", "writer": "content_draft"}.get(agent_id),
    )
    monkeypatch.setattr(
        "app.session.blackboard._load_subscriptions",
        lambda: {"writer": ["research_result"]},
    )

    session_id = manager.create_session()
    supervisor = SupervisorAgent(configs["supervisor"], session_id, SilentEmitter())
    result = asyncio.run(supervisor.run("produce an evidence-based article"))
    blackboard = read_blackboard(session_id)

    assert result == "final synthesized answer"
    assert FakeLLMClient.writer_received_research is True
    assert blackboard["research_result"]["value"] == "verified research"
    assert blackboard["content_draft"]["value"] == "draft from research"
