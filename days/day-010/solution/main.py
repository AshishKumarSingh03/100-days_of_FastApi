"""
Day 010 Solution: Mini Project - In-Memory CRUD API
Complete CRUD API applying all concepts from Days 1-9.
"""

from fastapi import FastAPI, HTTPException, Depends, APIRouter
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict
from datetime import datetime
import asyncio

app = FastAPI(
    title="In-Memory CRUD API",
    description="Complete CRUD API with in-memory storage",
    version="1.0.0"
)

# Pydantic Models
class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=0, le=120)
    bio: Optional[str] = Field(None, max_length=500)

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, ge=0, le=120)
    bio: Optional[str] = Field(None, max_length=500)

class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    is_active: bool = True

class UserSummary(BaseModel):
    id: int
    name: str
    email: str

class PostBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    user_id: int

class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)

class PostResponse(PostBase):
    id: int
    created_at: datetime
    updated_at: datetime
    author: UserSummary

# In-memory databases
users_db: Dict[int, Dict] = {}
posts_db: Dict[int, Dict] = {}
next_user_id = 1
next_post_id = 1

# Helper functions
def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Get user by ID"""
    return users_db.get(user_id)

def get_post_by_id(post_id: int) -> Optional[Dict]:
    """Get post by ID"""
    return posts_db.get(post_id)

def get_posts_by_user(user_id: int) -> List[Dict]:
    """Get all posts by user"""
    return [post for post in posts_db.values() if post["user_id"] == user_id]

def validate_user_exists(user_id: int) -> Dict:
    """Validate user exists and return user data"""
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def validate_post_exists(post_id: int) -> Dict:
    """Validate post exists and return post data"""
    post = get_post_by_id(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

# Pagination dependency
async def get_pagination(
    skip: int = Field(0, ge=0, description="Number of items to skip"),
    limit: int = Field(10, ge=1, le=100, description="Number of items to return")
) -> Dict[str, int]:
    """Pagination parameters"""
    return {"skip": skip, "limit": limit}

# Search dependency
async def get_search_params(
    search: Optional[str] = Field(None, description="Search term"),
    sort_by: Optional[str] = Field("name", description="Sort field"),
    order: Optional[str] = Field("asc", regex="^(asc|desc)$", description="Sort order")
) -> Dict[str, str]:
    """Search and sort parameters"""
    return {"search": search, "sort_by": sort_by, "order": order}

# CRUD Operations for Users
@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate):
    """Create a new user"""
    global next_user_id
    
    # Check if email already exists
    for existing_user in users_db.values():
        if existing_user["email"] == user.email:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    now = datetime.now()
    new_user = {
        "id": next_user_id,
        **user.model_dump(),
        "created_at": now,
        "updated_at": now,
        "is_active": True
    }
    
    users_db[next_user_id] = new_user
    next_user_id += 1
    
    return new_user

@app.get("/users/", response_model=List[UserResponse])
async def list_users(
    pagination: Dict = Depends(get_pagination),
    search_params: Dict = Depends(get_search_params)
):
    """List users with pagination, search, and sorting"""
    users = list(users_db.values())
    
    # Apply search filter
    if search_params["search"]:
        search_term = search_params["search"].lower()
        users = [
            user for user in users
            if search_term in user["name"].lower() or search_term in user["email"].lower()
        ]
    
    # Apply sorting
    sort_field = search_params["sort_by"]
    reverse = search_params["order"] == "desc"
    
    if sort_field in ["name", "email", "age", "created_at"]:
        users.sort(key=lambda x: x[sort_field], reverse=reverse)
    
    # Apply pagination
    skip = pagination["skip"]
    limit = pagination["limit"]
    
    return users[skip:skip + limit]

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """Get user by ID"""
    user = validate_user_exists(user_id)
    return user

@app.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate):
    """Update user partially"""
    user = validate_user_exists(user_id)
    
    # Get only the fields that were provided
    update_data = user_update.model_dump(exclude_unset=True)
    
    # Check if email is being updated and already exists
    if "email" in update_data:
        for existing_user in users_db.values():
            if existing_user["email"] == update_data["email"] and existing_user["id"] != user_id:
                raise HTTPException(status_code=400, detail="Email already registered")
    
    # Update user
    user.update(update_data)
    user["updated_at"] = datetime.now()
    
    return user

@app.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int):
    """Delete user and their posts"""
    user = validate_user_exists(user_id)
    
    # Delete user's posts
    posts_to_delete = get_posts_by_user(user_id)
    for post in posts_to_delete:
        del posts_db[post["id"]]
    
    # Delete user
    del users_db[user_id]
    
    return None

# CRUD Operations for Posts
@app.post("/posts/", response_model=PostResponse, status_code=201)
async def create_post(post: PostCreate):
    """Create a new post"""
    global next_post_id
    
    # Validate user exists
    validate_user_exists(post.user_id)
    
    now = datetime.now()
    new_post = {
        "id": next_post_id,
        **post.model_dump(),
        "created_at": now,
        "updated_at": now
    }
    
    posts_db[next_post_id] = new_post
    next_post_id += 1
    
    # Add author information
    author = get_user_by_id(post.user_id)
    new_post["author"] = {
        "id": author["id"],
        "name": author["name"],
        "email": author["email"]
    }
    
    return new_post

@app.get("/posts/", response_model=List[PostResponse])
async def list_posts(
    pagination: Dict = Depends(get_pagination),
    search_params: Dict = Depends(get_search_params),
    user_id: Optional[int] = Field(None, description="Filter by user ID")
):
    """List posts with pagination, search, and filtering"""
    posts = list(posts_db.values())
    
    # Filter by user ID if provided
    if user_id:
        validate_user_exists(user_id)
        posts = [post for post in posts if post["user_id"] == user_id]
    
    # Apply search filter
    if search_params["search"]:
        search_term = search_params["search"].lower()
        posts = [
            post for post in posts
            if search_term in post["title"].lower() or search_term in post["content"].lower()
        ]
    
    # Apply sorting
    sort_field = search_params["sort_by"]
    reverse = search_params["order"] == "desc"
    
    if sort_field in ["title", "created_at", "user_id"]:
        posts.sort(key=lambda x: x[sort_field], reverse=reverse)
    
    # Add author information to all posts
    for post in posts:
        author = get_user_by_id(post["user_id"])
        post["author"] = {
            "id": author["id"],
            "name": author["name"],
            "email": author["email"]
        }
    
    # Apply pagination
    skip = pagination["skip"]
    limit = pagination["limit"]
    
    return posts[skip:skip + limit]

@app.get("/posts/{post_id}", response_model=PostResponse)
async def get_post(post_id: int):
    """Get post by ID"""
    post = validate_post_exists(post_id)
    
    # Add author information
    author = get_user_by_id(post["user_id"])
    post["author"] = {
        "id": author["id"],
        "name": author["name"],
        "email": author["email"]
    }
    
    return post

@app.patch("/posts/{post_id}", response_model=PostResponse)
async def update_post(post_id: int, post_update: PostUpdate):
    """Update post partially"""
    post = validate_post_exists(post_id)
    
    # Get only the fields that were provided
    update_data = post_update.model_dump(exclude_unset=True)
    
    # Update post
    post.update(update_data)
    post["updated_at"] = datetime.now()
    
    # Add author information
    author = get_user_by_id(post["user_id"])
    post["author"] = {
        "id": author["id"],
        "name": author["name"],
        "email": author["email"]
    }
    
    return post

@app.delete("/posts/{post_id}", status_code=204)
async def delete_post(post_id: int):
    """Delete post"""
    post = validate_post_exists(post_id)
    del posts_db[post_id]
    return None

# User-Post relationships
@app.get("/users/{user_id}/posts", response_model=List[PostResponse])
async def get_user_posts(
    user_id: int,
    pagination: Dict = Depends(get_pagination)
):
    """Get all posts by a specific user"""
    validate_user_exists(user_id)
    
    posts = get_posts_by_user(user_id)
    
    # Add author information
    for post in posts:
        author = get_user_by_id(post["user_id"])
        post["author"] = {
            "id": author["id"],
            "name": author["name"],
            "email": author["email"]
        }
    
    # Apply pagination
    skip = pagination["skip"]
    limit = pagination["limit"]
    
    return posts[skip:skip + limit]

# Statistics and health endpoints
@app.get("/stats")
async def get_stats():
    """Get database statistics"""
    return {
        "total_users": len(users_db),
        "total_posts": len(posts_db),
        "active_users": sum(1 for user in users_db.values() if user["is_active"]),
        "users_with_posts": len(set(post["user_id"] for post in posts_db.values()))
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "in-memory",
        "total_records": len(users_db) + len(posts_db)
    }

# Utility endpoints
@app.delete("/reset", status_code=204)
async def reset_database():
    """Reset all data (for testing)"""
    global users_db, posts_db, next_user_id, next_post_id
    users_db.clear()
    posts_db.clear()
    next_user_id = 1
    next_post_id = 1
    return None

@app.post("/seed")
async def seed_database():
    """Seed database with sample data"""
    global next_user_id, next_post_id
    
    # Clear existing data
    users_db.clear()
    posts_db.clear()
    
    # Seed users
    sample_users = [
        {"name": "Alice Johnson", "email": "alice@example.com", "age": 28, "bio": "Software developer"},
        {"name": "Bob Smith", "email": "bob@example.com", "age": 32, "bio": "Data scientist"},
        {"name": "Charlie Brown", "email": "charlie@example.com", "age": 25, "bio": "UI/UX designer"}
    ]
    
    now = datetime.now()
    for user_data in sample_users:
        user = {
            "id": next_user_id,
            **user_data,
            "created_at": now,
            "updated_at": now,
            "is_active": True
        }
        users_db[next_user_id] = user
        next_user_id += 1
    
    # Seed posts
    sample_posts = [
        {"title": "Getting started with FastAPI", "content": "FastAPI is amazing...", "user_id": 1},
        {"title": "Async programming in Python", "content": "Async/await patterns...", "user_id": 1},
        {"title": "Data science best practices", "content": "Data cleaning is important...", "user_id": 2},
        {"title": "UI design principles", "content": "User-centered design...", "user_id": 3}
    ]
    
    for post_data in sample_posts:
        post = {
            "id": next_post_id,
            **post_data,
            "created_at": now,
            "updated_at": now
        }
        posts_db[next_post_id] = post
        next_post_id += 1
    
    return {"message": "Database seeded successfully", "users": len(users_db), "posts": len(posts_db)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
