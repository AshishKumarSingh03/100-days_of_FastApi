"""
Day 011 Solution: Pydantic Schemas & ORM Integration
Demonstrates comprehensive schema patterns and ORM integration.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

app = FastAPI(
    title="Pydantic Schemas & ORM Integration",
    description="Comprehensive schema patterns demonstration",
    version="1.0.0"
)

# Mock ORM Models (simulating SQLAlchemy)
class MockORMUser:
    """Mock ORM User class (simulating SQLAlchemy model)"""
    def __init__(self, id: int, email: str, name: str, password_hash: str, age: int, is_active: bool = True):
        self.id = id
        self.email = email
        self.name = name
        self.password_hash = password_hash  # Sensitive field
        self.age = age
        self.is_active = is_active
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

class MockORMPost:
    """Mock ORM Post class"""
    def __init__(self, id: int, title: str, content: str, user_id: int):
        self.id = id
        self.title = title
        self.content = content
        self.user_id = user_id
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

# In-memory ORM database
orm_users_db: Dict[int, MockORMUser] = {}
orm_posts_db: Dict[int, MockORMPost] = {}
next_user_id = 1
next_post_id = 1

# Pydantic Schemas

# Base schemas with inheritance
class UserBase(BaseModel):
    """Base user schema with common fields"""
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100)
    age: int = Field(..., ge=0, le=120)

class UserCreate(UserBase):
    """Schema for user creation (includes password)"""
    password: str = Field(..., min_length=8, max_length=100)
    confirm_password: str
    
    def validate_passwords_match(self):
        """Validate that passwords match"""
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self

class UserUpdate(BaseModel):
    """Schema for user updates (all fields optional)"""
    email: Optional[EmailStr] = None
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    age: Optional[int] = Field(None, ge=0, le=120)
    is_active: Optional[bool] = None

class UserResponse(UserBase):
    """Schema for user response (excludes sensitive fields)"""
    id: int
    created_at: datetime
    updated_at: datetime
    is_active: bool
    
    model_config = ConfigDict(from_attributes=True)

class UserSummary(BaseModel):
    """Minimal user schema for list views"""
    id: int
    name: str
    email: str
    
    model_config = ConfigDict(from_attributes=True)

class UserWithPosts(UserResponse):
    """User schema including their posts"""
    posts: List['PostResponse'] = []
    
    model_config = ConfigDict(from_attributes=True)

# Post schemas
class PostBase(BaseModel):
    """Base post schema"""
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    user_id: int

class PostCreate(PostBase):
    """Schema for post creation"""
    pass

class PostUpdate(BaseModel):
    """Schema for post updates"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)

class PostResponse(PostBase):
    """Schema for post response"""
    id: int
    created_at: datetime
    updated_at: datetime
    author: UserSummary
    
    model_config = ConfigDict(from_attributes=True)

class PostWithUser(PostResponse):
    """Post schema with full user information"""
    author: UserResponse
    
    model_config = ConfigDict(from_attributes=True)

# Enum schemas
class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    MODERATOR = "moderator"

class UserAdminResponse(UserResponse):
    """Admin user schema with additional fields"""
    role: UserRole = UserRole.USER
    last_login: Optional[datetime] = None
    is_verified: bool = False
    
    model_config = ConfigDict(from_attributes=True)

# Computed field schemas
class UserStats(BaseModel):
    """User statistics with computed fields"""
    id: int
    name: str
    post_count: int
    account_age_days: int
    
    @property
    def is_active_user(self) -> bool:
        """Computed field: determine if user is active based on post count"""
        return self.post_count > 0
    
    @property
    def user_level(self) -> str:
        """Computed field: determine user level based on posts"""
        if self.post_count >= 50:
            return "Expert"
        elif self.post_count >= 10:
            return "Advanced"
        elif self.post_count >= 1:
            return "Beginner"
        else:
            return "New"

# Schema transformation helpers
def orm_to_schema(orm_obj, schema_class):
    """Convert ORM object to Pydantic schema"""
    return schema_class.model_validate(orm_obj)

def orm_list_to_schema(orm_list, schema_class):
    """Convert list of ORM objects to Pydantic schemas"""
    return [schema_class.model_validate(obj) for obj in orm_list]

# CRUD Operations with schema transformation

@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user_data: UserCreate):
    """Create user with schema validation"""
    global next_user_id
    
    # Validate passwords match
    try:
        user_data.validate_passwords_match()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    # Check if email already exists
    for user in orm_users_db.values():
        if user.email == user_data.email:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create ORM user
    password_hash = f"hashed_{user_data.password}"  # In real app, use proper hashing
    orm_user = MockORMUser(
        id=next_user_id,
        email=user_data.email,
        name=user_data.name,
        password_hash=password_hash,
        age=user_data.age
    )
    
    orm_users_db[next_user_id] = orm_user
    next_user_id += 1
    
    # Convert to response schema (excludes password_hash automatically)
    return orm_to_schema(orm_user, UserResponse)

@app.get("/users/", response_model=List[UserSummary])
async def list_users(skip: int = 0, limit: int = 10):
    """List users with summary schema"""
    users = list(orm_users_db.values())[skip:skip + limit]
    return orm_list_to_schema(users, UserSummary)

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """Get user with full response schema"""
    user = orm_users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return orm_to_schema(user, UserResponse)

@app.get("/users/{user_id}/with-posts", response_model=UserWithPosts)
async def get_user_with_posts(user_id: int):
    """Get user with their posts (nested schema)"""
    user = orm_users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user's posts
    user_posts = [post for post in orm_posts_db.values() if post.user_id == user_id]
    
    # Convert to schemas
    user_schema = orm_to_schema(user, UserResponse)
    post_schemas = orm_list_to_schema(user_posts, PostResponse)
    
    # Add author info to posts
    for post_schema in post_schemas:
        post_schema.author = UserSummary.model_validate(user)
    
    return UserWithPosts(
        **user_schema.model_dump(),
        posts=post_schemas
    )

@app.get("/users/{user_id}/admin", response_model=UserAdminResponse)
async def get_user_admin_info(user_id: int):
    """Get user with admin information"""
    user = orm_users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create admin response
    admin_response = UserAdminResponse.model_validate(user)
    admin_response.role = UserRole.ADMIN if user.id == 1 else UserRole.USER
    admin_response.is_verified = user.is_active
    
    return admin_response

@app.get("/users/{user_id}/stats", response_model=UserStats)
async def get_user_statistics(user_id: int):
    """Get user statistics with computed fields"""
    user = orm_users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Calculate statistics
    user_posts = [post for post in orm_posts_db.values() if post.user_id == user_id]
    account_age_days = (datetime.now() - user.created_at).days
    
    return UserStats(
        id=user.id,
        name=user.name,
        post_count=len(user_posts),
        account_age_days=account_age_days
    )

@app.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate):
    """Update user with partial schema"""
    user = orm_users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update only provided fields
    update_data = user_update.model_dump(exclude_unset=True)
    
    if "email" in update_data:
        # Check for duplicate email
        for existing_user in orm_users_db.values():
            if existing_user.email == update_data["email"] and existing_user.id != user_id:
                raise HTTPException(status_code=400, detail="Email already registered")
        user.email = update_data["email"]
    
    if "name" in update_data:
        user.name = update_data["name"]
    
    if "age" in update_data:
        user.age = update_data["age"]
    
    if "is_active" in update_data:
        user.is_active = update_data["is_active"]
    
    user.updated_at = datetime.now()
    
    return orm_to_schema(user, UserResponse)

# Post operations with schema relationships
@app.post("/posts/", response_model=PostResponse, status_code=201)
async def create_post(post_data: PostCreate):
    """Create post with user validation"""
    global next_post_id
    
    # Validate user exists
    if post_data.user_id not in orm_users_db:
        raise HTTPException(status_code=400, detail="User not found")
    
    # Create ORM post
    orm_post = MockORMPost(
        id=next_post_id,
        title=post_data.title,
        content=post_data.content,
        user_id=post_data.user_id
    )
    
    orm_posts_db[next_post_id] = orm_post
    next_post_id += 1
    
    # Convert to response schema with author
    author = orm_users_db[post_data.user_id]
    author_schema = UserSummary.model_validate(author)
    
    post_response = PostResponse.model_validate(orm_post)
    post_response.author = author_schema
    
    return post_response

@app.get("/posts/", response_model=List[PostResponse])
async def list_posts(skip: int = 0, limit: int = 10):
    """List posts with author information"""
    posts = list(orm_posts_db.values())[skip:skip + limit]
    
    # Convert to schemas with author info
    post_schemas = []
    for post in posts:
        author = orm_users_db.get(post.user_id)
        if author:
            author_schema = UserSummary.model_validate(author)
            post_schema = PostResponse.model_validate(post)
            post_schema.author = author_schema
            post_schemas.append(post_schema)
    
    return post_schemas

@app.get("/posts/{post_id}", response_model=PostWithUser)
async def get_post_with_user(post_id: int):
    """Get post with full user information"""
    post = orm_posts_db.get(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    author = orm_users_db.get(post.user_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    
    author_schema = UserResponse.model_validate(author)
    post_schema = PostResponse.model_validate(post)
    post_schema.author = author_schema
    
    return PostWithUser(**post_schema.model_dump())

# Schema demonstration endpoints
@app.get("/schema-demo/user/{user_id}")
async def demo_user_schemas(user_id: int):
    """Demonstrate different user schemas for same user"""
    user = orm_users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user's posts for stats
    user_posts = [post for post in orm_posts_db.values() if post.user_id == user_id]
    account_age_days = (datetime.now() - user.created_at).days
    
    return {
        "user_summary": UserSummary.model_validate(user).model_dump(),
        "user_response": UserResponse.model_validate(user).model_dump(),
        "user_admin": UserAdminResponse.model_validate(user).model_dump(),
        "user_stats": UserStats(
            id=user.id,
            name=user.name,
            post_count=len(user_posts),
            account_age_days=account_age_days
        ).model_dump(),
        "computed_fields": {
            "is_active_user": len(user_posts) > 0,
            "user_level": "Expert" if len(user_posts) >= 10 else "Beginner"
        }
    }

@app.get("/schema-demo/comparison")
async def demo_schema_comparison():
    """Compare different schemas and their use cases"""
    sample_user = MockORMUser(
        id=1,
        email="demo@example.com",
        name="Demo User",
        password_hash="secret_hash",
        age=30
    )
    
    return {
        "orm_object": {
            "id": sample_user.id,
            "email": sample_user.email,
            "name": sample_user.name,
            "has_password_hash": hasattr(sample_user, 'password_hash')
        },
        "user_summary": UserSummary.model_validate(sample_user).model_dump(),
        "user_response": UserResponse.model_validate(sample_user).model_dump(),
        "excluded_fields": {
            "password_hash": "Excluded from API responses for security"
        },
        "schema_purposes": {
            "UserSummary": "For list views, minimal data",
            "UserResponse": "For detail views, standard fields",
            "UserAdmin": "For admin views, includes sensitive fields",
            "UserStats": "For analytics, includes computed fields"
        }
    }

# Health and stats endpoints
@app.get("/health")
async def health_check():
    """Health check with schema validation"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "orm_users": len(orm_users_db),
        "orm_posts": len(orm_posts_db)
    }

@app.get("/stats/schemas")
async def get_schema_stats():
    """Get statistics about schema usage"""
    return {
        "total_users": len(orm_users_db),
        "total_posts": len(orm_posts_db),
        "users_with_posts": len(set(post.user_id for post in orm_posts_db.values())),
        "available_schemas": [
            "UserSummary", "UserResponse", "UserAdmin", "UserStats",
            "PostResponse", "PostWithUser"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
