"""
Example 2: Domain-based Router Organization
Demonstrates organizing routers by business domain.
"""

from fastapi import FastAPI, APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="Domain-based Router Organization")

# Models
class UserBase(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    age: int = Field(..., ge=0, le=120)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

class UserResponse(UserBase):
    id: int
    created_at: datetime

class PostBase(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)

class PostCreate(PostBase):
    user_id: int

class PostResponse(PostBase):
    id: int
    user_id: int
    created_at: datetime

# Mock databases
users_db = {}
posts_db = {}
next_user_id = 1
next_post_id = 1

# Dependencies
async def get_current_user():
    """Mock authentication"""
    return {"user_id": 1, "name": "Current User"}

async def get_admin_user():
    """Mock admin authentication"""
    return {"user_id": 1, "name": "Admin", "is_admin": True}

# Domain-based routers
auth_router = APIRouter(
    prefix="/auth",
    tags=["authentication"]
)

public_router = APIRouter(
    prefix="/public",
    tags=["public content"]
)

admin_router = APIRouter(
    prefix="/admin",
    tags=["administration"],
    dependencies=[Depends(get_admin_user)]
)

# Authentication domain routes
@auth_router.post("/login")
async def login():
    """Login endpoint"""
    return {"access_token": "mock_token", "token_type": "bearer"}

@auth_router.post("/register", response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate):
    """Register new user"""
    global next_user_id
    
    user = {
        "id": next_user_id,
        **user_data.model_dump(exclude={"password"}),
        "created_at": datetime.now()
    }
    
    users_db[next_user_id] = user
    next_user_id += 1
    
    return user

@auth_router.get("/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user info"""
    return current_user

@auth_router.post("/logout")
async def logout():
    """Logout endpoint"""
    return {"message": "Logged out successfully"}

# Public content domain routes
@public_router.get("/posts", response_model=List[PostResponse])
async def list_public_posts(skip: int = 0, limit: int = 10):
    """List public posts"""
    posts = list(posts_db.values())[skip:skip + limit]
    return posts

@public_router.get("/posts/{post_id}", response_model=PostResponse)
async def get_public_post(post_id: int):
    """Get public post by ID"""
    post = posts_db.get(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@public_router.get("/users", response_model=List[UserResponse])
async def list_public_users(skip: int = 0, limit: int = 10):
    """List public users (limited info)"""
    users = list(users_db.values())[skip:skip + limit]
    return users

# Administration domain routes
@admin_router.get("/stats")
async def get_admin_stats():
    """Get admin statistics"""
    return {
        "total_users": len(users_db),
        "total_posts": len(posts_db),
        "system_status": "healthy"
    }

@admin_router.get("/users")
async def get_admin_users():
    """Admin view of all users"""
    return {
        "users": list(users_db.values()),
        "total": len(users_db)
    }

@admin_router.post("/posts", response_model=PostResponse, status_code=201)
async def admin_create_post(post_data: PostCreate):
    """Admin can create posts for any user"""
    global next_post_id
    
    # Validate user exists
    if post_data.user_id not in users_db:
        raise HTTPException(status_code=400, detail="User not found")
    
    post = {
        "id": next_post_id,
        **post_data.model_dump(),
        "created_at": datetime.now()
    }
    
    posts_db[next_post_id] = post
    next_post_id += 1
    
    return post

@admin_router.delete("/users/{user_id}")
async def admin_delete_user(user_id: int):
    """Admin can delete any user"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Delete user's posts
    posts_to_delete = [post for post in posts_db.values() if post["user_id"] == user_id]
    for post in posts_to_delete:
        del posts_db[post["id"]]
    
    # Delete user
    del users_db[user_id]
    
    return {"message": f"User {user_id} and their posts deleted"}

# Include routers in main app
app.include_router(auth_router)
app.include_router(public_router)
app.include_router(admin_router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Domain-based Router Organization",
        "domains": {
            "authentication": "/auth",
            "public_content": "/public",
            "administration": "/admin"
        }
    }

# To run: uvicorn domain_based_routers:app --reload
