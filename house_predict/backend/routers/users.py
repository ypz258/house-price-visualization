"""
Users API Router for Beijing Housing Price Analysis System.
Provides user profile and admin user management endpoints.
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, Query, status
from pydantic import BaseModel, Field, validator

from deps import get_current_user, require_admin
from services.user_service import (
    get_user_by_id, get_user_by_username, update_user, delete_user, list_users
)

router = APIRouter(prefix="/api/users", tags=["users"])


class UpdateProfileRequest(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    password: Optional[str] = Field(None, min_length=6, max_length=100)

    @validator('username')
    def validate_username(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Username cannot be empty')
        return v.strip() if v else v


class AdminUpdateUserRequest(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    password: Optional[str] = Field(None, min_length=6, max_length=100)
    role: Optional[str] = Field(None, pattern="^(user|admin)$")


@router.get("/me")
async def get_my_profile(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Get current user's profile."""
    return {
        "code": 200,
        "message": "success",
        "data": current_user
    }


@router.put("/me")
async def update_my_profile(
    request: UpdateProfileRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """Update current user's profile (username and/or password)."""
    if request.username and request.username != current_user["username"]:
        existing = get_user_by_username(request.username)
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists")
    success = update_user(
        user_id=current_user["id"],
        username=request.username,
        password=request.password
    )
    if not success:
        raise HTTPException(status_code=400, detail="No changes provided")
    updated_user = get_user_by_id(current_user["id"])
    return {
        "code": 200,
        "message": "Profile updated",
        "data": updated_user
    }


@router.get("")
async def admin_list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: Dict[str, Any] = Depends(require_admin)
) -> Dict[str, Any]:
    """Admin: list all users with pagination."""
    result = list_users(page=page, page_size=page_size)
    return {
        "code": 200,
        "message": "success",
        "data": result
    }


@router.put("/{user_id}")
async def admin_update_user(
    user_id: int,
    request: AdminUpdateUserRequest,
    _admin: Dict[str, Any] = Depends(require_admin)
) -> Dict[str, Any]:
    """Admin: update any user's info."""
    target = get_user_by_id(user_id)
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    if request.username and request.username != target["username"]:
        existing = get_user_by_username(request.username)
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists")
    update_user(user_id, username=request.username, password=request.password, role=request.role)
    return {
        "code": 200,
        "message": "User updated",
        "data": get_user_by_id(user_id)
    }


@router.delete("/{user_id}")
async def admin_delete_user(
    user_id: int,
    _admin: Dict[str, Any] = Depends(require_admin)
) -> Dict[str, Any]:
    """Admin: delete a user."""
    if not delete_user(user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "code": 200,
        "message": "User deleted"
    }
