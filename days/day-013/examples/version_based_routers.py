"""
Example 3: Version-based Router Organization
Demonstrates organizing routers by API version.
"""

from fastapi import FastAPI, APIRouter, HTTPException
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime

app = FastAPI(title="Version-based Router Organization")

# Models
class UserBaseV1(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    age: int = Field(..., ge=0, le=120)

class UserBaseV2(UserBaseV1):
    bio: Optional[str] = Field(None, max_length=500)
    is_verified: bool = False

class UserCreateV1(UserBaseV1):
    password: str = Field(..., min_length=8)

class UserCreateV2(UserBaseV2):
    password: str = Field(..., min_length=8)
    confirm_password: str

class UserResponseV1(UserBaseV1):
    id: int
    created_at: datetime

class UserResponseV2(UserBaseV2):
    id: int
    created_at: datetime
    last_login: Optional[datetime] = None
    post_count: int = 0

class PostBase(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)

class PostCreateV1(PostBase):
    user_id: int

class PostCreateV2(PostBase):
    user_id: int
    tags: List[str] = []
    is_published: bool = True

class PostResponseV1(PostBase):
    id: int
    user_id: int
    created_at: datetime

class PostResponseV2(PostResponseV1):
    tags: List[str] = []
    is_published: bool = True
    view_count: int = 0

# Mock databases
users_db = {}
posts_db = {}
next_user_id = 1
next_post_id = 1

# Version-based routers
v1_router = APIRouter(
    prefix="/v1",
    tags=["v1"]
)

v2_router = APIRouter(
    prefix="/v2",
    tags=["v2"]
)

# V1 Routes (Basic functionality)
@v1_router.post("/users", response_model=UserResponseV1, status_code=201)
async def create_user_v1(user_data: UserCreateV1):
    """V1: Create user (basic)"""
    global next_user_id
    
    user = {
        "id": next_user_id,
        **user_data.model_dump(exclude={"password"}),
        "created_at": datetime.now()
    }
    
    users_db[next_user_id] = user
    next_user_id += 1
    
    return user

@v1_router.get("/users", response_model=List[UserResponseV1])
async def list_users_v1(skip: int = 0, limit: int = 10):
    """V1: List users (basic)"""
    users = list(users_db.values())[skip:skip + limit]
    return users

@v1_router.get("/users/{user_id}", response_model=UserResponseV1)
async def get_user_v1(user_id: int):
    """V1: Get user by ID (basic)"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@v1_router.post("/posts", response_model=PostResponseV1, status_code=201)
async def create_post_v1(post_data: PostCreateV1):
    """V1: Create post (basic)"""
    global next_post_id
    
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

@v1_router.get("/posts", response_model=List[PostResponseV1])
async def list_posts_v1(skip: int = 0, limit: int = 10):
    """V1: List posts (basic)"""
    posts = list(posts_db.values())[skip:skip + limit]
    return posts

# V2 Routes (Enhanced functionality)
@v2_router.post("/users", response_model=UserResponseV2, status_code=201)
async def create_user_v2(user_data: UserCreateV2):
    """V2: Create user (enhanced)"""
    global next_user_id
    
    if user_data.password != user_data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    
    user = {
        "id": next_user_id,
        **user_data.model_dump(exclude={"password", "confirm_password"}),
        "created_at": datetime.now(),
        "last_login": None,
        "post_count": 0
    }
    
    users_db[next_user_id] = user
    next_user_id += 1
    
    return user

@v2_router.get("/users", response_model=List[UserResponseV2])
async def list_users_v2(
    skip: int = 0, 
    limit: int = 10,
    include_stats: bool = False,
    verified_only: bool = False
):
    """V2: List users (enhanced with filters and stats)"""
    users = list(users_db.values())
    
    # Apply filters
    if verified_only:
        users = [u for u in users if u.get("is_verified", False)]
    
    # Add stats if requested
    if include_stats:
        for user in users:
            user_posts = [p for p in posts_db.values() if p["user_id"] == user["id"]]
            user["post_count"] = len(user_posts)
    
    return users[skip:skip + limit]

@v2_router.get("/users/{user_id}", response_model=UserResponseV2)
async def get_user_v2(user_id: int, include_posts: bool = False):
    """V2: Get user by ID (enhanced with optional posts)"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Add post count
    user_posts = [p for p in posts_db.values() if p["user_id"] == user_id]
    user["post_count"] = len(user_posts)
    
    # Include posts if requested
    if include_posts:
        user["posts"] = user_posts
    
    return user

@v2_router.patch("/users/{user_id}/verify")
async def verify_user_v2(user_id: int):
    """V2: Verify user (new feature)"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user["is_verified"] = True
    return {"message": f"User {user_id} verified", "user": user}

@v2_router.post("/posts", response_model=PostResponseV2, status_code=201)
async def create_post_v2(post_data: PostCreateV2):
    """V2: Create post (enhanced with tags and publishing)"""
    global next_post_id
    
    if post_data.user_id not in users_db:
        raise HTTPException(status_code=400, detail="User not found")
    
    post = {
        "id": next_post_id,
        **post_data.model_dump(),
        "created_at": datetime.now(),
        "view_count": 0
    }
    
    posts_db[next_post_id] = post
    next_post_id += 1
    
    return post

@v2_router.get("/posts", response_model=List[PostResponseV2])
async def list_posts_v2(
    skip: int = 0, 
    limit: int = 10,
    published_only: bool = True,
    tag: Optional[str] = None
):
    """V2: List posts (enhanced with filters)"""
    posts = list(posts_db.values())
    
    # Apply filters
    if published_only:
        posts = [p for p in posts if p.get("is_published", True)]
    
    if tag:
        posts = [p for p in posts if tag in p.get("tags", [])]
    
    return posts[skip:skip + limit]

@v2_router.post("/posts/{post_id}/view")
async def increment_post_view_v2(post_id: int):
    """V2: Increment post view count (new feature)"""
    post = posts_db.get(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    post["view_count"] = post.get("view_count", 0) + 1
    return {"view_count": post["view_count"]}

# API router for versioning
api_router = APIRouter(prefix="/api")

# Include version routers in API router
api_router.include_router(v1_router)
api_router.include_router(v2_router)

# Include API router in main app
app.include_router(api_router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Version-based Router Organization",
        "versions": {
            "v1": "/api/v1 (basic functionality)",
            "v2": "/api/v2 (enhanced functionality)"
        },
        "v2_features": [
            "User verification",
            "User bio field",
            "Post tags and publishing",
            "Post view counting",
            "Enhanced filtering",
            "Optional data inclusion"
        ]
    }

@app.get("/version-comparison")
async def compare_versions():
    """Compare V1 and V2 features"""
    return {
        "v1_features": {
            "users": ["Basic CRUD", "Name, email, age"],
            "posts": ["Basic CRUD", "Title, content"]
        },
        "v2_features": {
            "users": ["Enhanced CRUD", "Bio, verification", "Statistics", "Optional post inclusion"],
            "posts": ["Enhanced CRUD", "Tags, publishing", "View counting", "Advanced filtering"]
        },
        "backward_compatibility": "V1 endpoints still available",
        "migration_path": "Gradual migration from V1 to V2 supported"
    }

# To run: uvicorn version_based_routers:app --reload
