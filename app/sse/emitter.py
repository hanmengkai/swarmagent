"""SSE Emitter — asyncio.Queue based, decouples inference from StreamingResponse."""
import asyncio
import json
import time
from typing import AsyncGenerator


class SSEEmitter:
    def __init__(self):
        self._queue: asyncio.Queue = asyncio.Queue()

    async def _emit(self, data: dict) -> None:
        line = f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
        await self._queue.put(line)

    async def emit_token(self, content: str, agent_id: str) -> None:
        await self._emit({"type": "token", "content": content, "agent_id": agent_id})

    async def emit_agent_switch(self, from_agent: str, to_agent: str, reason: str = "") -> None:
        await self._emit({
            "type": "agent_switch",
            "from": from_agent,
            "to": to_agent,
            "reason": reason,
        })

    async def emit_tool_call(self, agent_id: str, tool_name: str, args: dict) -> None:
        await self._emit({
            "type": "tool_call",
            "agent_id": agent_id,
            "tool": tool_name,
            "args": args,
        })

    async def emit_tool_result(self, agent_id: str, tool_name: str, result: str) -> None:
        await self._emit({
            "type": "tool_result",
            "agent_id": agent_id,
            "tool": tool_name,
            "result": result[:500],  # truncate for display
        })

    async def emit_error(self, agent_id: str, message: str) -> None:
        await self._emit({"type": "error", "agent_id": agent_id, "message": message})

    async def emit_done(self, session_id: str, total_tokens: int = 0, duration_ms: int = 0) -> None:
        await self._emit({
            "type": "done",
            "session_id": session_id,
            "total_tokens": total_tokens,
            "duration_ms": duration_ms,
            "ts": time.time(),
        })
        await self._queue.put(None)  # sentinel → stop stream()

    async def stream(self) -> AsyncGenerator[str, None]:
        while True:
            chunk = await self._queue.get()
            if chunk is None:
                break
            yield chunk
