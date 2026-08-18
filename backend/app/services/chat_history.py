"""Chat history — persist and retrieve conversation sessions per user."""

import json
import uuid
import logging
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
HISTORY_PATH = DATA_DIR / "chat_history.json"


def _load() -> dict:
    if HISTORY_PATH.exists():
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save(data: dict) -> None:
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_exchange(
    username: str,
    session_id: str,
    user_msg: str,
    ai_msg: str,
    meta: dict | None = None,
) -> None:
    """Append a user+AI exchange to a session."""
    data = _load()
    if username not in data:
        data[username] = {}
    if session_id not in data[username]:
        data[username][session_id] = {
            "id": session_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "title": user_msg[:60] + ("..." if len(user_msg) > 60 else ""),
            "messages": [],
        }
    now = datetime.now(timezone.utc).isoformat()
    data[username][session_id]["messages"].extend([
        {"role": "user", "content": user_msg, "timestamp": now},
        {"role": "ai", "content": ai_msg, "timestamp": now, "meta": meta},
    ])
    _save(data)


def get_sessions(username: str) -> list[dict]:
    """Return list of all session summaries for a user, newest first."""
    data = _load()
    sessions = list(data.get(username, {}).values())
    return sorted(sessions, key=lambda s: s["created_at"], reverse=True)


def get_session(username: str, session_id: str) -> dict | None:
    data = _load()
    return data.get(username, {}).get(session_id)


def delete_session(username: str, session_id: str) -> bool:
    data = _load()
    if username in data and session_id in data[username]:
        del data[username][session_id]
        _save(data)
        return True
    return False


def new_session_id() -> str:
    return str(uuid.uuid4())
