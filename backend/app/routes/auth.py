"""Authentication routes — login and register."""

import re

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.auth import authenticate_user, create_access_token, register_user

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


class RegisterRequest(BaseModel):
    username: str
    password: str


@router.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    username = authenticate_user(request.username, request.password)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = create_access_token(username)
    return LoginResponse(access_token=token, username=username)


@router.post("/auth/register", response_model=LoginResponse)
async def register(request: RegisterRequest):
    username = request.username.strip().lower()
    password = request.password

    if not username or len(username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters.")
    if not re.match(r"^[a-z0-9_]+$", username):
        raise HTTPException(status_code=400, detail="Username may only contain letters, numbers, and underscores.")
    if len(password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")

    if not register_user(username, password):
        raise HTTPException(status_code=409, detail="Username already exists.")

    token = create_access_token(username)
    return LoginResponse(access_token=token, username=username)
