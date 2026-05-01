"""
Auth API Router for Beijing Housing Price Analysis System.
Provides user registration and login endpoints.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, validator
from typing import Dict, Any

from services.user_service import (
    create_user, get_user_by_username, verify_password, create_access_token
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    password: str = Field(..., min_length=6, max_length=100, description="Password")

    @validator('username')
    def validate_username(cls, v):
        if not v.strip():
            raise ValueError('Username cannot be empty')
        return v.strip()


class LoginRequest(BaseModel):
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")


@router.post("/register")
async def register(request: RegisterRequest) -> Dict[str, Any]:
    """Register a new user account."""
    existing = get_user_by_username(request.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    user = create_user(request.username, request.password)
    token = create_access_token({"user_id": user["id"], "role": user["role"]})
    return {
        "code": 200,
        "message": "Registration successful",
        "data": {
            "token": token,
            "user": user
        }
    }


@router.post("/login")
async def login(request: LoginRequest) -> Dict[str, Any]:
    """Login and receive a JWT token."""
    user = get_user_by_username(request.username)
    if not user or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    token = create_access_token({"user_id": user["id"], "role": user["role"]})
    return {
        "code": 200,
        "message": "Login successful",
        "data": {
            "token": token,
            "user": {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"]
            }
        }
    }
