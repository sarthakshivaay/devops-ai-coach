"""
User management API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from api.schemas import UserResponse, MessageResponse
from api.auth import get_current_user
from utils.user_manager import UserManager
from utils.rbac import Role

router = APIRouter(prefix="/users", tags=["Users"])

class CreateUserRequest:
    def __init__(self, username: str, email: str, password: str, role: str = "viewer"):
        self.username = username
        self.email = email
        self.password = password
        self.role = role

class UpdateUserRequest:
    def __init__(self, email: str = None, role: str = None):
        self.email = email
        self.role = role

class ChangePasswordRequest:
    def __init__(self, old_password: str, new_password: str):
        self.old_password = old_password
        self.new_password = new_password

@router.get("", response_model=List[UserResponse])
async def list_users(current_user: dict = Depends(get_current_user)):
    """List all users (admin only)"""
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    users = UserManager.list_users()
    return users or []

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, current_user: dict = Depends(get_current_user)):
    """Get user by ID"""
    # Users can only view their own info unless they're admin
    if current_user['user_id'] != user_id and current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    user = UserManager.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

@router.post("", response_model=MessageResponse)
async def create_user(
    username: str,
    email: str,
    password: str,
    role: str = "viewer",
    current_user: dict = Depends(get_current_user)
):
    """Create a new user (admin only)"""
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Only admins can create users")
    
    if role not in ["admin", "operator", "viewer"]:
        raise HTTPException(status_code=400, detail="Invalid role")
    
    result = UserManager.create_user(username, email, password, role)
    
    if result['success']:
        return {"message": f"User {username} created successfully", "success": True}
    
    raise HTTPException(status_code=400, detail=result.get('error', 'Failed to create user'))

@router.post("/{user_id}/change-password", response_model=MessageResponse)
async def change_password(
    user_id: int,
    old_password: str,
    new_password: str,
    current_user: dict = Depends(get_current_user)
):
    """Change user password"""
    # Users can only change their own password
    if current_user['user_id'] != user_id:
        raise HTTPException(status_code=403, detail="Can only change your own password")
    
    result = UserManager.change_password(user_id, old_password, new_password)
    
    if result['success']:
        return {"message": result['message'], "success": True}
    
    raise HTTPException(status_code=400, detail=result.get('error'))

@router.get("/audit/logs")
async def get_audit_logs(
    hours: int = 24,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Get audit logs (admin only)"""
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Only admins can view audit logs")
    
    logs = UserManager.get_audit_logs(hours=hours, limit=limit)
    return {
        "total": len(logs),
        "logs": logs
    }
