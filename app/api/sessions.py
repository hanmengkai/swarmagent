"""Session API — list sessions, get/set context."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.session import manager as session_manager
from app.session import history

router = APIRouter()


class ContextUpdate(BaseModel):
    content: str


@router.get("/sessions")
async def list_sessions():
    return {"sessions": session_manager.list_sessions()}


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    if not session_manager.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    return {
        "session_id": session_id,
        "context": session_manager.read_context(session_id),
        "history": history.load_events(session_id),
    }


@router.post("/sessions/{session_id}/context")
async def update_context(session_id: str, body: ContextUpdate):
    """Inject context into a running session (context intervention)."""
    if not session_manager.session_exists(session_id):
        session_manager.create_session()
    session_manager.write_context(session_id, body.content)
    return {"ok": True, "session_id": session_id}


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session and all its data."""
    if not session_manager.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    session_manager.delete_session(session_id)
    return {"ok": True}


@router.delete("/sessions/{session_id}/context")
async def clear_context(session_id: str):
    session_manager.write_context(session_id, "")
    return {"ok": True}
