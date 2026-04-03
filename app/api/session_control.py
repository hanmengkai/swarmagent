"""Session control API — pause/resume/inject."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.session import manager
from app.session.signal_handler import create_pause_signal, remove_pause_signal, inject_message

router = APIRouter()


class InjectRequest(BaseModel):
    message: str


@router.post("/sessions/{session_id}/pause")
async def pause_session(session_id: str):
    """Pause agent execution in this session."""
    if not manager.session_exists(session_id):
        raise HTTPException(404, "Session not found")
    create_pause_signal(session_id)
    return {"status": "paused", "session_id": session_id}


@router.post("/sessions/{session_id}/resume")
async def resume_session(session_id: str):
    """Resume paused session."""
    if not manager.session_exists(session_id):
        raise HTTPException(404, "Session not found")
    remove_pause_signal(session_id)
    return {"status": "resumed", "session_id": session_id}


@router.post("/sessions/{session_id}/inject")
async def inject_to_session(session_id: str, req: InjectRequest):
    """Inject a message into running session."""
    if not manager.session_exists(session_id):
        raise HTTPException(404, "Session not found")
    inject_message(session_id, req.message)
    return {"status": "injected", "session_id": session_id}


@router.get("/sessions/{session_id}/context")
async def get_context(session_id: str):
    """Get current context.md content."""
    if not manager.session_exists(session_id):
        raise HTTPException(404, "Session not found")
    content = manager.read_context(session_id)
    return {"session_id": session_id, "context": content}


@router.put("/sessions/{session_id}/context")
async def update_context(session_id: str, req: InjectRequest):
    """Update context.md for this session."""
    if not manager.session_exists(session_id):
        raise HTTPException(404, "Session not found")
    manager.write_context(session_id, req.message)
    return {"status": "updated", "session_id": session_id}
