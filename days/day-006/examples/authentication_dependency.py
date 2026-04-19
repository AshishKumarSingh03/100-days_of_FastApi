"""
Example 2: Authentication Dependency
Demonstrates how to implement authentication using dependency injection.
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Dict, Optional

app = FastAPI()
security = HTTPBearer()

# Mock user database
users_db = {
    "user1": {"id": 1, "name": "John Doe", "email": "john@example.com"},
    "user2": {"id": 2, "name": "Jane Smith", "email": "jane@example.com"},
    "admin": {"id": 3, "name": "Admin User", "email": "admin@example.com", "is_admin": True}
}

# Mock token database (in real app, use JWT)
tokens_db = {
    "token123": "user1",
    "token456": "user2",
    "token789": "admin"
}

# Authentication dependency
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Validate token and return current user"""
    token = credentials.credentials
    
    # Check if token exists
    if token not in tokens_db:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get username from token
    username = tokens_db[token]
    user = users_db.get(username)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

# Admin-only dependency (extends auth dependency)
async def get_current_admin(current_user: Dict = Depends(get_current_user)):
    """Check if current user is admin"""
    if not current_user.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user

# Models
class UserInfo(BaseModel):
    id: int
    name: str
    email: str

class AdminInfo(UserInfo):
    is_admin: bool = True

# Protected endpoints
@app.get("/users/me", response_model=UserInfo)
async def get_current_user_info(current_user: Dict = Depends(get_current_user)):
    """Get current user info (requires authentication)"""
    return current_user

@app.get("/admin/dashboard")
async def admin_dashboard(admin_user: Dict = Depends(get_current_admin)):
    """Admin dashboard (requires admin permissions)"""
    return {
        "message": "Welcome to admin dashboard",
        "admin": admin_user["name"],
        "total_users": len(users_db)
    }

@app.get("/protected-data")
async def get_protected_data(current_user: Dict = Depends(get_current_user)):
    """Get protected data (requires authentication)"""
    return {
        "data": "This is protected data",
        "accessed_by": current_user["name"],
        "user_id": current_user["id"]
    }

# Public endpoint (no authentication required)
@app.get("/public")
async def public_endpoint():
    """Public endpoint (no authentication required)"""
    return {"message": "This is public data"}

# Endpoint with optional authentication
@app.get("/optional-auth")
async def optional_auth(current_user: Optional[Dict] = Depends(get_current_user)):
    """Endpoint that works with or without authentication"""
    if current_user:
        return {
            "message": "Authenticated user",
            "user": current_user["name"]
        }
    else:
        return {"message": "Anonymous user"}

# To run: uvicorn authentication_dependency:app --reload
