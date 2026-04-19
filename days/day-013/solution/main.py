"""
Day 013 Solution: FastAPI Router Organization & Modular Architecture
Demonstrates advanced router patterns and modular organization strategies.
"""

from fastapi import FastAPI, HTTPException, Depends, APIRouter
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

# Main FastAPI app
app = FastAPI(
    title="Modular FastAPI Architecture",
    description="Advanced router organization demonstration",
    version="1.0.0"
)

# Pydantic Models
class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=0, le=120)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

class UserResponse(UserBase):
    id: int
    created_at: datetime
    is_active: bool = True

class PostBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)

class PostCreate(PostBase):
    user_id: int

class PostResponse(PostBase):
    id: int
    user_id: int
    created_at: datetime
    author_name: str

class CommentBase(BaseModel):
    content: str = Field(..., min_length=1)
    post_id: int

class CommentCreate(CommentBase):
    user_id: int

class CommentResponse(CommentBase):
    id: int
    user_id: int
    created_at: datetime
    author_name: str

# Mock Database
users_db = {}
posts_db = {}
comments_db = {}
next_user_id = 1
next_post_id = 1
next_comment_id = 1

# Dependencies
async def get_current_user():
    """Mock authentication dependency"""
    return {"user_id": 1, "name": "Current User"}

async def get_admin_user():
    """Mock admin authentication dependency"""
    return {"user_id": 1, "name": "Admin User", "is_admin": True}

# Resource-based Routers
users_router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(get_current_user)]
)

posts_router = APIRouter(
    prefix="/posts",
    tags=["posts"]
)

comments_router = APIRouter(
    prefix="/comments",
    tags=["comments"]
)

# Domain-based Routers
auth_router = APIRouter(
    prefix="/auth",
    tags=["authentication"]
)

admin_router = APIRouter(
    prefix="/admin",
    tags=["administration"],
    dependencies=[Depends(get_admin_user)]
)

# Version-based Routers
v1_router = APIRouter(
    prefix="/v1",
    tags=["v1"]
)

v2_router = APIRouter(
    prefix="/v2",
    tags=["v2"]
)

# User Routes (Resource-based)
@users_router.post("/", response_model=UserResponse, status_code=201)
async def create_user(user_data: UserCreate):
    """Create user"""
    global next_user_id
    
    user = {
        "id": next_user_id,
        **user_data.model_dump(exclude={"password"}),
        "created_at": datetime.now(),
        "is_active": True
    }
    
    users_db[next_user_id] = user
    next_user_id += 1
    
    return user

@users_router.get("/", response_model=List[UserResponse])
async def list_users(skip: int = 0, limit: int = 10):
    """List users with pagination"""
    users = list(users_db.values())[skip:skip + limit]
    return users

@users_router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """Get user by ID"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@users_router.delete("/{user_id}", status_code=204)
async def delete_user(user_id: int):
    """Delete user and their posts/comments"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Delete user's posts
    user_posts = [post for post in posts_db.values() if post["user_id"] == user_id]
    for post in user_posts:
        # Delete post's comments
        post_comments = [c for c in comments_db.values() if c["post_id"] == post["id"]]
        for comment in post_comments:
            del comments_db[comment["id"]]
        del posts_db[post["id"]]
    
    # Delete user
    del users_db[user_id]
    return None

# Post Routes (Resource-based)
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
    """List posts with pagination"""
    posts = list(posts_db.values())[skip:skip + limit]
    return posts

@posts_router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: int):
    """Get post by ID"""
    post = posts_db.get(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@posts_router.delete("/{post_id}", status_code=204)
async def delete_post(post_id: int):
    """Delete post and its comments"""
    post = posts_db.get(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Delete post's comments
    post_comments = [c for c in comments_db.values() if c["post_id"] == post_id]
    for comment in post_comments:
        del comments_db[comment["id"]]
    
    # Delete post
    del posts_db[post_id]
    return None

# Comment Routes (Resource-based)
@comments_router.post("/", response_model=CommentResponse, status_code=201)
async def create_comment(comment_data: CommentCreate):
    """Create comment"""
    global next_comment_id
    
    # Validate post and user exist
    if comment_data.post_id not in posts_db:
        raise HTTPException(status_code=400, detail="Post not found")
    if comment_data.user_id not in users_db:
        raise HTTPException(status_code=400, detail="User not found")
    
    user = users_db[comment_data.user_id]
    comment = {
        "id": next_comment_id,
        **comment_data.model_dump(),
        "created_at": datetime.now(),
        "author_name": user["name"]
    }
    
    comments_db[next_comment_id] = comment
    next_comment_id += 1
    
    return comment

@comments_router.get("/post/{post_id}", response_model=List[CommentResponse])
async def get_post_comments(post_id: int):
    """Get all comments for a post"""
    if post_id not in posts_db:
        raise HTTPException(status_code=404, detail="Post not found")
    
    comments = [c for c in comments_db.values() if c["post_id"] == post_id]
    return comments

# Authentication Routes (Domain-based)
@auth_router.post("/login")
async def login():
    """Login endpoint"""
    return {"access_token": "mock_token", "token_type": "bearer"}

@auth_router.post("/logout")
async def logout():
    """Logout endpoint"""
    return {"message": "Logged out successfully"}

@auth_router.get("/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user info"""
    return current_user

# Admin Routes (Domain-based)
@admin_router.get("/stats")
async def get_admin_stats():
    """Get admin statistics"""
    return {
        "total_users": len(users_db),
        "total_posts": len(posts_db),
        "total_comments": len(comments_db),
        "active_users": sum(1 for u in users_db.values() if u["is_active"])
    }

@admin_router.get("/users/{user_id}/posts")
async def get_user_posts_admin(user_id: int):
    """Admin view of user's posts"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_posts = [post for post in posts_db.values() if post["user_id"] == user_id]
    return {
        "user": users_db[user_id],
        "posts": user_posts,
        "post_count": len(user_posts)
    }

# Version 1 Routes (Version-based)
@v1_router.get("/users/", response_model=List[UserResponse])
async def list_users_v1(skip: int = 0, limit: int = 10):
    """V1: List users (basic)"""
    users = list(users_db.values())[skip:skip + limit]
    return users

@v1_router.get("/posts/", response_model=List[PostResponse])
async def list_posts_v1(skip: int = 0, limit: int = 10):
    """V1: List posts (basic)"""
    posts = list(posts_db.values())[skip:skip + limit]
    return posts

# Version 2 Routes (Version-based)
@v2_router.get("/users/", response_model=List[Dict[str, Any]])
async def list_users_v2(skip: int = 0, limit: int = 10, include_stats: bool = False):
    """V2: List users with optional stats"""
    users = list(users_db.values())[skip:skip + limit]
    
    if include_stats:
        for user in users:
            user_posts = [post for post in posts_db.values() if post["user_id"] == user["id"]]
            user["post_count"] = len(user_posts)
            user["comment_count"] = len([
                c for c in comments_db.values() 
                if c["user_id"] == user["id"]
            ])
    
    return users

@v2_router.get("/posts/", response_model=List[Dict[str, Any]])
async def list_posts_v2(skip: int = 0, limit: int = 10, include_comments: bool = False):
    """V2: List posts with optional comments"""
    posts = list(posts_db.values())[skip:skip + limit]
    
    if include_comments:
        for post in posts:
            post_comments = [c for c in comments_db.values() if c["post_id"] == post["id"]]
            post["comments"] = post_comments
            post["comment_count"] = len(post_comments)
    
    return posts

# Nested Router Example
user_profile_router = APIRouter(
    prefix="/profile",
    tags=["user profile"]
)

@user_profile_router.get("/{user_id}")
async def get_user_profile(user_id: int):
    """Get user profile"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_posts = [post for post in posts_db.values() if post["user_id"] == user_id]
    user_comments = [c for c in comments_db.values() if c["user_id"] == user_id]
    
    return {
        "user": user,
        "stats": {
            "post_count": len(user_posts),
            "comment_count": len(user_comments)
        },
        "recent_posts": user_posts[-5:],
        "recent_comments": user_comments[-5:]
    }

# Include nested router in users router
users_router.include_router(user_profile_router)

# API Router (for versioning)
api_router = APIRouter(prefix="/api")

# Include version routers in API router
api_router.include_router(v1_router)
api_router.include_router(v2_router)

# Cross-router communication example
@app.get("/dashboard")
async def get_dashboard():
    """Dashboard combining data from multiple routers"""
    return {
        "user_stats": {
            "total": len(users_db),
            "active": sum(1 for u in users_db.values() if u["is_active"])
        },
        "content_stats": {
            "posts": len(posts_db),
            "comments": len(comments_db)
        },
        "recent_activity": {
            "latest_posts": sorted(posts_db.values(), key=lambda x: x["created_at"], reverse=True)[:5],
            "latest_comments": sorted(comments_db.values(), key=lambda x: x["created_at"], reverse=True)[:5]
        }
    }

# Event handlers
@app.on_event("startup")
async def startup_event():
    """Application startup"""
    print("FastAPI Modular Architecture starting up...")
    print("Available routers:")
    print("- /users (resource-based)")
    print("- /posts (resource-based)")
    print("- /comments (resource-based)")
    print("- /auth (domain-based)")
    print("- /admin (domain-based)")
    print("- /api/v1 (version-based)")
    print("- /api/v2 (version-based)")

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown"""
    print("FastAPI Modular Architecture shutting down...")

# Include all routers in main app
app.include_router(users_router)
app.include_router(posts_router)
app.include_router(comments_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(api_router)

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "FastAPI Modular Architecture",
        "version": "1.0.0",
        "available_endpoints": {
            "resource_based": {
                "users": "/users",
                "posts": "/posts",
                "comments": "/comments"
            },
            "domain_based": {
                "auth": "/auth",
                "admin": "/admin"
            },
            "version_based": {
                "v1": "/api/v1",
                "v2": "/api/v2"
            },
            "nested": {
                "user_profile": "/users/profile/{user_id}"
            }
        },
        "documentation": "/docs",
        "redoc": "/redoc"
    }

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "router_count": len(app.routes),
        "database_stats": {
            "users": len(users_db),
            "posts": len(posts_db),
            "comments": len(comments_db)
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
