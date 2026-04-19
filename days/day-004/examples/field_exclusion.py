"""
Example 4: Field Exclusion Patterns
Demonstrates how to exclude sensitive fields from responses.
"""

from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

app = FastAPI()

# Internal database model (contains sensitive fields)
class UserDB(BaseModel):
    id: int
    name: str
    email: str
    password_hash: str  # Sensitive - never expose
    is_admin: bool     # Sensitive - admin status
    last_login: datetime  # Sensitive - tracking info

# Public response model (excludes sensitive fields)
class UserPublic(BaseModel):
    id: int
    name: str
    email: str

# Admin response model (includes all fields)
class UserAdmin(BaseModel):
    id: int
    name: str
    email: str
    password_hash: str
    is_admin: bool
    last_login: datetime

# Sample database
users_db = [
    UserDB(
        id=1,
        name="John Doe",
        email="john@example.com",
        password_hash="hashed_password_123",
        is_admin=False,
        last_login=datetime.now()
    ),
    UserDB(
        id=2,
        name="Admin User",
        email="admin@example.com",
        password_hash="hashed_admin_456",
        is_admin=True,
        last_login=datetime.now()
    )
]

@app.get("/users/{user_id}", response_model=UserPublic)
async def get_user_public(user_id: int):
    """Get user info (public view - excludes sensitive data)"""
    user = next((u for u in users_db if u.id == user_id), None)
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

@app.get("/admin/users/{user_id}", response_model=UserAdmin)
async def get_user_admin(user_id: int, admin_key: Optional[str] = Query(None)):
    """Get user info (admin view - includes all sensitive data)"""
    # Simple admin check (in real app, use proper authentication)
    if admin_key != "secret_admin_key":
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Admin access required")
    
    user = next((u for u in users_db if u.id == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

# Alternative approach: Use exclude parameter
@app.get("/users/{user_id}/minimal")
async def get_user_minimal(user_id: int):
    """Get minimal user info using exclude parameter"""
    user = next((u for u in users_db if u.id == user_id), None)
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="User not found")
    
    # Exclude sensitive fields
    return user.model_dump(exclude={
        'password_hash',
        'is_admin',
        'last_login'
    })

# To run: uvicorn field_exclusion:app --reload
