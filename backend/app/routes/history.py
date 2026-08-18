"""Chat history endpoints — list, get, and delete sessions."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.deps import require_auth
from app.services import chat_history

router = APIRouter()


class SessionSummary(BaseModel):
    id: str
    created_at: str
    title: str
    message_count: int


class MessageModel(BaseModel):
    role: str
    content: str
    timestamp: str
    meta: dict | None = None


class SessionDetail(BaseModel):
    id: str
    created_at: str
    title: str
    messages: list[MessageModel]


@router.get("/history", response_model=list[SessionSummary])
def list_sessions(username: str = Depends(require_auth)):
    sessions = chat_history.get_sessions(username)
    return [
        SessionSummary(
            id=s["id"],
            created_at=s["created_at"],
            title=s["title"],
            message_count=len(s["messages"]),
        )
        for s in sessions
    ]


@router.get("/history/{session_id}", response_model=SessionDetail)
def get_session(session_id: str, username: str = Depends(require_auth)):
    session = chat_history.get_session(username, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionDetail(
        id=session["id"],
        created_at=session["created_at"],
        title=session["title"],
        messages=[MessageModel(**m) for m in session["messages"]],
    )


@router.delete("/history/{session_id}")
def delete_session(session_id: str, username: str = Depends(require_auth)):
    if not chat_history.delete_session(username, session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    return {"message": "Session deleted"}
