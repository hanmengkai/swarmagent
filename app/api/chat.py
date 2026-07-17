"""POST /v1/agents/{agent_id}/chat → SSE stream"""
import asyncio
import time
from uuid import UUID

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.core.config import get_agent_config, get_default_agent_id
from app.core.supervisor import SupervisorAgent
from app.session import manager as session_manager
from app.session import history
from app.sse.emitter import SSEEmitter

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    session_id: UUID | None = None


async def _run_agent(
    agent_id: str,
    session_id: str,
    message: str,
    chat_history: list[dict],
    emitter: SSEEmitter,
) -> None:
    start = time.time()
    try:
        config = get_agent_config(agent_id)
        agent = SupervisorAgent(config=config, session_id=session_id, emitter=emitter)
        result = await agent.run(message, history=chat_history)

        # Persist assistant response
        history.append_event(session_id, {"role": "assistant", "content": result})

        duration_ms = int((time.time() - start) * 1000)
        await emitter.emit_done(session_id, duration_ms=duration_ms)
    except Exception as e:
        await emitter.emit_error(agent_id, str(e))
        await emitter.emit_done(session_id)


@router.post("/agents/{agent_id}/chat")
async def chat(agent_id: str, req: ChatRequest):
    # Use supervisor as default
    if agent_id == "default":
        agent_id = get_default_agent_id()

    # Session management
    session_id = str(req.session_id) if req.session_id else None
    if not session_id or not session_manager.session_exists(session_id):
        session_id = session_manager.create_session()

    # Load history and persist user message
    chat_history = history.to_messages(session_id)
    history.append_event(session_id, {"role": "user", "content": req.message})

    emitter = SSEEmitter()

    # Run agent in background — don't await, let SSE stream
    asyncio.create_task(
        _run_agent(agent_id, session_id, req.message, chat_history, emitter)
    )

    return StreamingResponse(
        emitter.stream(),
        media_type="text/event-stream",
        headers={
            "X-Session-Id": session_id,
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
