"""Agent base class — builds system prompt and runs ReAct loop."""
import time
from pathlib import Path

from app.core.config import AgentConfig
from app.core.llm_client import LLMClient
from app.core.tool_registry import get_tools_schema, get_handler, load_all_tools
from app.session.manager import read_context
from app.session.blackboard import get_subscribed_context, write_artifact, get_producer_key
from app.core.retry import CheckpointManager
from app.sse.emitter import SSEEmitter

load_all_tools()

_PROMPT_FILES = ["SOUL.md", "AGENTS.md", "USER.md"]


class Agent:
    def __init__(
        self,
        config: AgentConfig,
        session_id: str,
        emitter: SSEEmitter,
    ):
        self.config = config
        self.agent_id = config.id
        self.session_id = session_id
        self.emitter = emitter
        self._llm = LLMClient(config)
        self._tools_schema = get_tools_schema(config.allowed_tools)
        self._checkpoints = CheckpointManager(f"sessions/{session_id}/checkpoints")

    def build_system_prompt(self) -> str:
        parts: list[str] = []
        workspace = self.config.workspace

        for fname in _PROMPT_FILES:
            fpath = workspace / fname
            if fpath.exists():
                parts.append(fpath.read_text(encoding="utf-8"))

        # Inject session context if present
        ctx = read_context(self.session_id)
        if ctx:
            parts.append(f"\n## 当前会话上下文\n\n{ctx}")

        # Inject blackboard artifacts this agent subscribes to
        bb_ctx = get_subscribed_context(self.session_id, self.agent_id)
        if bb_ctx:
            parts.append(f"\n## 黑板共享成果（来自其他 Agent）\n\n{bb_ctx}")

        return "\n\n---\n\n".join(parts)

    async def run(self, user_message: str, history: list[dict] | None = None) -> str:
        from app.session.signal_handler import SignalHandler

        system_prompt = self.build_system_prompt()

        # Try to resume from checkpoint (allows recovery after failure)
        checkpoint_data = self._checkpoints.load(self.agent_id, "messages")
        if checkpoint_data and checkpoint_data.get("user_message") == user_message:
            messages: list[dict] = checkpoint_data["messages"]
            await self.emitter.emit_token(f"\n[从检查点恢复，已有 {len(messages)} 条消息]\n", self.agent_id)
        else:
            messages = [{"role": "system", "content": system_prompt}]
            if history:
                messages.extend(history)
            messages.append({"role": "user", "content": user_message})

        full_text = ""
        max_iterations = 10  # guard against infinite tool loops
        signal_handler = SignalHandler(self.session_id)

        for iteration in range(max_iterations):
            # Process signals (pause/inject/approval) before each iteration
            injected = await signal_handler.process_signals()
            if injected:
                for msg in injected:
                    messages.append({"role": "user", "content": f"[注入消息] {msg}"})
                    await self.emitter.emit_token(f"\n[收到注入消息: {msg[:50]}...]\n", self.agent_id)

            iteration_text = ""
            pending_tool_calls: list[dict] = []
            finish_type = "done"

            async for chunk in self._llm.stream_chat(messages, self._tools_schema or None):
                if chunk.type == "token":
                    iteration_text += chunk.content
                    await self.emitter.emit_token(chunk.content, self.agent_id)
                elif chunk.type == "tool_calls_done":
                    pending_tool_calls = chunk.tool_calls
                    finish_type = "tool_calls"
                elif chunk.type == "done":
                    finish_type = "done"

            full_text += iteration_text

            if finish_type == "done" or not pending_tool_calls:
                break

            # Append assistant message with tool_calls
            messages.append({
                "role": "assistant",
                "content": iteration_text or None,
                "tool_calls": pending_tool_calls,
            })

            messages.extend(await self.execute_tool_calls(pending_tool_calls))

            # Save checkpoint after each iteration (enables resume on failure)
            self._checkpoints.save(
                self.agent_id, "messages",
                {"user_message": user_message, "messages": messages, "iteration": iteration},
            )

        # Write final result to blackboard for downstream agents
        if full_text:
            producer_key = get_producer_key(self.agent_id)
            if producer_key:
                write_artifact(self.session_id, producer_key, full_text, self.agent_id)

        # Clean up checkpoint on successful completion
        self._checkpoints.cleanup(self.agent_id, keep_last=0)

        return full_text

    async def execute_tool_calls(self, tool_calls: list[dict]) -> list[dict]:
        """Execute one model turn of tool calls.

        ``spawn_agent`` calls are independent by definition, so a turn made
        entirely of spawn calls is joined concurrently. Mixed or mutating
        tool calls remain ordered to avoid surprising side effects.
        """
        async def execute_one(tool_call: dict) -> dict:
            tool_name = tool_call["function"]["name"]
            args = LLMClient.parse_args(tool_call["function"]["arguments"])
            await self.emitter.emit_tool_call(self.agent_id, tool_name, args)
            result = await self.handle_tool_call(tool_name, args)
            await self.emitter.emit_tool_result(self.agent_id, tool_name, str(result))
            return {
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": str(result),
            }

        if tool_calls and all(
            call["function"]["name"] == "spawn_agent" for call in tool_calls
        ):
            return list(await __import__("asyncio").gather(
                *(execute_one(call) for call in tool_calls)
            ))

        results = []
        for tool_call in tool_calls:
            results.append(await execute_one(tool_call))
        return results

    async def handle_tool_call(self, tool_name: str, args: dict) -> str:
        from app.session.signal_handler import SignalHandler

        # Check approval gate for high-risk tool execution
        if self._is_high_risk(tool_name):
            signal_handler = SignalHandler(self.session_id)
            desc = f"Agent [{self.agent_id}] 即将执行高风险操作: {tool_name}({args})"
            await self.emitter.emit_token(f"\n[等待审批: {tool_name}]\n", self.agent_id)
            approved = await signal_handler.request_approval("high_risk_code", desc)
            if not approved:
                return f"[操作已被用户拒绝: {tool_name}]"

        handler_factory = get_handler(tool_name)
        if handler_factory is None:
            return f"[未知工具: {tool_name}]"
        handler = handler_factory(self)
        try:
            return await handler(**args)
        except Exception as e:
            await self.emitter.emit_error(self.agent_id, str(e))
            return f"[工具执行错误: {e}]"

    def _is_high_risk(self, tool_name: str) -> bool:
        """Only coder's mcp_exec requires approval (matches high_risk_code gate)."""
        return self.agent_id == "coder" and tool_name == "mcp_exec"
