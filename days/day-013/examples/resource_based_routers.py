"""
Example 1: Resource-based Router Organization
Demonstrates organizing routers by resource/entity.
"""

from fastapi import FastAPI, APIRouter, HTTPException
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="Resource-based Router Organization")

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
    author_name: str

# Mock databases
users_db = {}
posts_db = {}
next_user_id = 1
next_post_id = 1

# Resource-based routers
users_router = APIRouter(
    prefix="/users",
    tags=["users"]
)

posts_router = APIRouter(
    prefix="/posts",
    tags=["posts"]
)

# User routes
@users_router.post("/", response_model=UserResponse, status_code=201)
async def create_user(user_data: UserCreate):
    """Create user"""
    global next_user_id
    
    user = {
        "id": next_user_id,
        **user_data.model_dump(exclude={"password"}),
        "created_at": datetime.now()
    }
    
    users_db[next_user_id] = user
    next_user_id += 1
    
    return user

@users_router.get("/", response_model=List[UserResponse])
async def list_users(skip: int = 0, limit: int = 10):
    """List users"""
    users = list(users_db.values())[skip:skip + limit]
    return users

@users_router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """Get user by ID"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Post routes
@posts_router.post("/", response_model=PostResponse, status_code=201)
async def create_post(post_data: PostCreate):
    """Create post"""
    global next_post_id
    
    # Validate user exists
    if post_data.user_id not in users_db:
        raise HTTPException(status_code=400, detail="User not found")
    
    user = users_db[post_data.user_id]
    post = {
        "id": next_post_id,
        **post_data.model_dump(),
        "created_at": datetime.now(),
        "author_name": user["name"]
    }
    
    posts_db[next_post_id] = post
    next_post_id += 1
    
    return post

@posts_router.get("/", response_model=List[PostResponse])
async def list_posts(skip: int = 0, limit: int = 10):
    """List posts"""
    posts = list(posts_db.values())[skip:skip + limit]
    return posts

@posts_router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: int):
    """Get post by ID"""
    post = posts_db.get(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

# Include routers in main app
app.include_router(users_router)
app.include_router(posts_router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Resource-based Router Organization",
        "available_routers": {
            "users": "/users",
            "posts": "/posts"
        }
    }

# To run: uvicorn resource_based_routers:app --reload
