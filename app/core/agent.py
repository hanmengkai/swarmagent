"""Agent base class — builds system prompt and runs ReAct loop."""
import time
from pathlib import Path

from app.core.config import AgentConfig
from app.core.llm_client import LLMClient
from app.core.tool_registry import get_tools_schema, get_handler, load_all_tools
from app.session.manager import read_context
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

        return "\n\n---\n\n".join(parts)

    async def run(self, user_message: str, history: list[dict] | None = None) -> str:
        from app.session.signal_handler import SignalHandler

        system_prompt = self.build_system_prompt()
        messages: list[dict] = [{"role": "system", "content": system_prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_message})

        full_text = ""
        max_iterations = 10  # guard against infinite tool loops
        signal_handler = SignalHandler(self.session_id)

        for _ in range(max_iterations):
            # Process signals before each iteration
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

            # Execute each tool call
            for tc in pending_tool_calls:
                tool_name = tc["function"]["name"]
                args = LLMClient.parse_args(tc["function"]["arguments"])

                await self.emitter.emit_tool_call(self.agent_id, tool_name, args)

                result = await self.handle_tool_call(tool_name, args)

                await self.emitter.emit_tool_result(self.agent_id, tool_name, str(result))

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": str(result),
                })

        return full_text

    async def handle_tool_call(self, tool_name: str, args: dict) -> str:
        handler_factory = get_handler(tool_name)
        if handler_factory is None:
            return f"[未知工具: {tool_name}]"
        handler = handler_factory(self)
        try:
            return await handler(**args)
        except Exception as e:
            await self.emitter.emit_error(self.agent_id, str(e))
            return f"[工具执行错误: {e}]"
