"""JWT authentication utilities with persistent user store."""

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from passlib.context import CryptContext

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "intelmesh-ai-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
_USERS_FILE = _DATA_DIR / "users.json"


def _load_users() -> dict[str, str]:
    """Load users from disk; seed with admin on first run."""
    if _USERS_FILE.exists():
        with open(_USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    users: dict[str, str] = {"admin": pwd_context.hash("admin123")}
    _save_users(users)
    return users


def _save_users(users: dict[str, str]) -> None:
    _DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(_USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def authenticate_user(username: str, password: str) -> str | None:
    """Return the username if credentials valid, else None."""
    users = _load_users()
    hashed = users.get(username)
    if hashed and verify_password(password, hashed):
        return username
    return None


def register_user(username: str, password: str) -> bool:
    """Register a new user. Returns False if username already taken."""
    users = _load_users()
    if username in users:
        return False
    users[username] = pwd_context.hash(password)
    _save_users(users)
    return True


def user_exists(username: str) -> bool:
    return username in _load_users()


def create_access_token(username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": username, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> str | None:
    """Return the username from a valid token, or None."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except jwt.PyJWTError:
        return None
