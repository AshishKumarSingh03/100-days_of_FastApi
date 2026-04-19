"""
Example 3: Modular CRUD with APIRouter
Demonstrates modular structure using APIRouter for better organization.
"""

from fastapi import FastAPI, APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI(title="Modular CRUD API")

# User Router
users_router = APIRouter(prefix="/users", tags=["users"])

# Models
class User(BaseModel):
    id: Optional[int] = None
    name: str = Field(..., min_length=1)
    email: str
    age: int = Field(..., ge=0, le=120)

# User database
users_db = {}
next_user_id = 1

# User CRUD operations
@users_router.post("/", response_model=User, status_code=201)
async def create_user(user: User):
    """Create user"""
    global next_user_id
    
    # Check for duplicate email
    for existing_user in users_db.values():
        if existing_user["email"] == user.email:
            raise HTTPException(status_code=400, detail="Email already exists")
    
    user.id = next_user_id
    users_db[next_user_id] = user.model_dump()
    next_user_id += 1
    return user

@users_router.get("/", response_model=List[User])
async def list_users(skip: int = 0, limit: int = 10):
    """List users with pagination"""
    users = list(users_db.values())
    return users[skip:skip + limit]

@users_router.get("/{user_id}", response_model=User)
async def get_user(user_id: int):
    """Get user by ID"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@users_router.put("/{user_id}", response_model=User)
async def update_user(user_id: int, user: User):
    """Update user"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.id = user_id
    users_db[user_id] = user.model_dump()
    return user

@users_router.delete("/{user_id}", status_code=204)
async def delete_user(user_id: int):
    """Delete user"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    del users_db[user_id]
    return None

# Post Router
posts_router = APIRouter(prefix="/posts", tags=["posts"])

# Post models
class Post(BaseModel):
    id: Optional[int] = None
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)
    user_id: int

class PostResponse(Post):
    author_name: str

# Post database
posts_db = {}
next_post_id = 1

# Helper to get user name
def get_user_name(user_id: int) -> str:
    """Get user name by ID"""
    user = users_db.get(user_id)
    return user["name"] if user else "Unknown"

# Post CRUD operations
@posts_router.post("/", response_model=PostResponse, status_code=201)
async def create_post(post: Post):
    """Create post"""
    global next_post_id
    
    # Validate user exists
    if post.user_id not in users_db:
        raise HTTPException(status_code=400, detail="User not found")
    
    post.id = next_post_id
    posts_db[next_post_id] = post.model_dump()
    next_post_id += 1
    
    # Add author name
    response_post = post.model_dump()
    response_post["author_name"] = get_user_name(post.user_id)
    
    return response_post

@posts_router.get("/", response_model=List[PostResponse])
async def list_posts(skip: int = 0, limit: int = 10):
    """List posts with pagination"""
    posts = list(posts_db.values())
    
    # Add author names
    for post in posts:
        post["author_name"] = get_user_name(post["user_id"])
    
    return posts[skip:skip + limit]

@posts_router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: int):
    """Get post by ID"""
    post = posts_db.get(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Add author name
    post["author_name"] = get_user_name(post["user_id"])
    
    return post

@posts_router.delete("/{post_id}", status_code=204)
async def delete_post(post_id: int):
    """Delete post"""
    if post_id not in posts_db:
        raise HTTPException(status_code=404, detail="Post not found")
    
    del posts_db[post_id]
    return None

# User-Posts relationship endpoint
@users_router.get("/{user_id}/posts", response_model=List[PostResponse])
async def get_user_posts(user_id: int):
    """Get all posts by a user"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_posts = [
        post for post in posts_db.values()
        if post["user_id"] == user_id
    ]
    
    # Add author names
    for post in user_posts:
        post["author_name"] = get_user_name(post["user_id"])
    
    return user_posts

# Statistics router
stats_router = APIRouter(prefix="/stats", tags=["statistics"])

@stats_router.get("/summary")
async def get_stats():
    """Get overall statistics"""
    return {
        "total_users": len(users_db),
        "total_posts": len(posts_db),
        "users_with_posts": len(set(post["user_id"] for post in posts_db.values())),
        "posts_per_user": len(posts_db) / max(len(users_db), 1)
    }

@stats_router.get("/users/{user_id}")
async def get_user_stats(user_id: int):
    """Get statistics for specific user"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_posts = [
        post for post in posts_db.values()
        if post["user_id"] == user_id
    ]
    
    return {
        "user_id": user_id,
        "user_name": get_user_name(user_id),
        "total_posts": len(user_posts),
        "average_post_length": sum(len(p["content"]) for p in user_posts) / max(len(user_posts), 1)
    }

# Include all routers
app.include_router(users_router)
app.include_router(posts_router)
app.include_router(stats_router)

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Modular CRUD API",
        "version": "1.0.0",
        "endpoints": {
            "users": "/users",
            "posts": "/posts",
            "stats": "/stats"
        },
        "docs": "/docs",
        "redoc": "/redoc"
    }

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "in-memory",
        "users_count": len(users_db),
        "posts_count": len(posts_db)
    }

# To run: uvicorn modular_crud:app --reload
