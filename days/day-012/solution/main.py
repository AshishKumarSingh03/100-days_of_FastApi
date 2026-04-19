"""
Day 012 Solution: CRUD Operations with Database
Demonstrates complete CRUD operations with async SQLAlchemy patterns.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="CRUD with Database",
    description="Complete CRUD operations with async database patterns",
    version="1.0.0"
)

# Mock AsyncSession (simulating SQLAlchemy)
class MockAsyncSession:
    """Mock async session simulating SQLAlchemy AsyncSession"""
    def __init__(self):
        self._data = {}
        self._transactions = []
        self._in_transaction = False
    
    async def begin(self):
        """Begin transaction"""
        self._in_transaction = True
        self._transactions.append({})
    
    async def commit(self):
        """Commit transaction"""
        if self._in_transaction:
            self._transactions.pop()
            self._in_transaction = False
    
    async def rollback(self):
        """Rollback transaction"""
        if self._in_transaction:
            self._transactions.pop()
            self._in_transaction = False
    
    async def add(self, obj):
        """Add object to session"""
        if hasattr(obj, 'id'):
            self._data[obj.id] = obj
    
    async def delete(self, obj):
        """Delete object from session"""
        if hasattr(obj, 'id') and obj.id in self._data:
            del self._data[obj.id]
    
    async def get(self, model_class, obj_id):
        """Get object by ID"""
        return self._data.get(obj_id)
    
    async def execute(self, query):
        """Execute query (mock)"""
        # Mock query execution
        return MockQueryResult(list(self._data.values()))
    
    async def refresh(self, obj):
        """Refresh object from database"""
        if hasattr(obj, 'id') and obj.id in self._data:
            updated_obj = self._data[obj.id]
            for key, value in updated_obj.__dict__.items():
                if not key.startswith('_'):
                    setattr(obj, key, value)
    
    async def __aenter__(self):
        """Async context manager entry"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if exc_type:
            await self.rollback()
        else:
            await self.commit()

class MockQueryResult:
    """Mock query result"""
    def __init__(self, data):
        self.data = data
    
    def scalars(self):
        """Return scalars"""
        return self.data
    
    def all(self):
        """Return all results"""
        return self.data

# Mock ORM Models
class MockORMUser:
    """Mock User ORM model"""
    def __init__(self, id: int, name: str, email: str, age: int, is_active: bool = True):
        self.id = id
        self.name = name
        self.email = email
        self.age = age
        self.is_active = is_active
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def model_dump(self) -> Dict[str, Any]:
        """Convert to dict"""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "age": self.age,
            "is_active": self.is_active,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

class MockORMPost:
    """Mock Post ORM model"""
    def __init__(self, id: int, title: str, content: str, user_id: int):
        self.id = id
        self.title = title
        self.content = content
        self.user_id = user_id
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def model_dump(self) -> Dict[str, Any]:
        """Convert to dict"""
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "user_id": self.user_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

# Pydantic Schemas
class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=0, le=120)

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, ge=0, le=120)
    is_active: Optional[bool] = None

class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    is_active: bool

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

# Repository Pattern Implementation
class UserRepository:
    """Repository pattern for User operations"""
    
    def __init__(self, db: MockAsyncSession):
        self.db = db
    
    async def create(self, user_create: UserCreate) -> MockORMUser:
        """Create user"""
        user = MockORMUser(
            id=len(self.db._data) + 1,
            **user_create.model_dump()
        )
        await self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user
    
    async def get_by_id(self, user_id: int) -> Optional[MockORMUser]:
        """Get user by ID"""
        return await self.db.get(MockORMUser, user_id)
    
    async def get_all(self, skip: int = 0, limit: int = 10) -> List[MockORMUser]:
        """Get all users with pagination"""
        result = await self.db.execute("SELECT * FROM users")
        users = result.scalars()
        return users[skip:skip + limit]
    
    async def update(self, user_id: int, user_update: UserUpdate) -> Optional[MockORMUser]:
        """Update user"""
        user = await self.get_by_id(user_id)
        if not user:
            return None
        
        update_data = user_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        user.updated_at = datetime.now()
        await self.db.commit()
        await self.db.refresh(user)
        return user
    
    async def delete(self, user_id: int) -> bool:
        """Delete user"""
        user = await self.get_by_id(user_id)
        if not user:
            return False
        
        await self.db.delete(user)
        await self.db.commit()
        return True
    
    async def bulk_create(self, users_data: List[UserCreate]) -> List[MockORMUser]:
        """Bulk create users"""
        users = []
        start_id = len(self.db._data) + 1
        
        for i, user_data in enumerate(users_data):
            user = MockORMUser(id=start_id + i, **user_data.model_dump())
            users.append(user)
            await self.db.add(user)
        
        await self.db.commit()
        return users

class PostRepository:
    """Repository pattern for Post operations"""
    
    def __init__(self, db: MockAsyncSession):
        self.db = db
    
    async def create(self, post_create: PostCreate) -> MockORMPost:
        """Create post"""
        post = MockORMPost(
            id=len(self.db._data) + 1,
            **post_create.model_dump()
        )
        await self.db.add(post)
        await self.db.commit()
        await self.db.refresh(post)
        return post
    
    async def get_by_id(self, post_id: int) -> Optional[MockORMPost]:
        """Get post by ID"""
        return await self.db.get(MockORMPost, post_id)
    
    async def get_by_user(self, user_id: int) -> List[MockORMPost]:
        """Get posts by user"""
        result = await self.db.execute("SELECT * FROM posts WHERE user_id = :user_id")
        posts = result.scalars()
        return [post for post in posts if post.user_id == user_id]
    
    async def update(self, post_id: int, post_update: PostUpdate) -> Optional[MockORMPost]:
        """Update post"""
        post = await self.get_by_id(post_id)
        if not post:
            return None
        
        update_data = post_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(post, field, value)
        
        post.updated_at = datetime.now()
        await self.db.commit()
        await self.db.refresh(post)
        return post
    
    async def delete(self, post_id: int) -> bool:
        """Delete post"""
        post = await self.get_by_id(post_id)
        if not post:
            return False
        
        await self.db.delete(post)
        await self.db.commit()
        return True

# Database dependency
async def get_db() -> MockAsyncSession:
    """Get database session"""
    return MockAsyncSession()

# Repository dependencies
async def get_user_repository(db: MockAsyncSession = Depends(get_db)) -> UserRepository:
    """Get user repository"""
    return UserRepository(db)

async def get_post_repository(db: MockAsyncSession = Depends(get_db)) -> PostRepository:
    """Get post repository"""
    return PostRepository(db)

# CRUD Operations Endpoints

# User CRUD
@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(
    user_data: UserCreate,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Create user with repository pattern"""
    try:
        user = await user_repo.create(user_data)
        return UserResponse(**user.model_dump())
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/users/", response_model=List[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 10,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """List users with pagination"""
    users = await user_repo.get_all(skip=skip, limit=limit)
    return [UserResponse(**user.model_dump()) for user in users]

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Get user by ID"""
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**user.model_dump())

@app.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Update user partially"""
    user = await user_repo.update(user_id, user_update)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**user.model_dump())

@app.delete("/users/{user_id}", status_code=204)
async def delete_user(
    user_id: int,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Delete user"""
    success = await user_repo.delete(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return None

# Post CRUD
@app.post("/posts/", response_model=PostResponse, status_code=201)
async def create_post(
    post_data: PostCreate,
    user_repo: UserRepository = Depends(get_user_repository),
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Create post with user validation"""
    # Validate user exists
    user = await user_repo.get_by_id(post_data.user_id)
    if not user:
        raise HTTPException(status_code=400, detail="User not found")
    
    try:
        post = await post_repo.create(post_data)
        return PostResponse(**post.model_dump())
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/posts/", response_model=List[PostResponse])
async def list_posts(
    skip: int = 0,
    limit: int = 10,
    post_repo: PostRepository = Depends(get_post_repository)
):
    """List posts with pagination"""
    result = await post_repo.db.execute("SELECT * FROM posts")
    posts = result.scalars()
    paginated_posts = posts[skip:skip + limit]
    return [PostResponse(**post.model_dump()) for post in paginated_posts]

@app.get("/posts/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: int,
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Get post by ID"""
    post = await post_repo.get_by_id(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return PostResponse(**post.model_dump())

@app.get("/users/{user_id}/posts", response_model=List[PostResponse])
async def get_user_posts(
    user_id: int,
    user_repo: UserRepository = Depends(get_user_repository),
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Get all posts by user"""
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    posts = await post_repo.get_by_user(user_id)
    return [PostResponse(**post.model_dump()) for post in posts]

@app.patch("/posts/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: int,
    post_update: PostUpdate,
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Update post partially"""
    post = await post_repo.update(post_id, post_update)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return PostResponse(**post.model_dump())

@app.delete("/posts/{post_id}", status_code=204)
async def delete_post(
    post_id: int,
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Delete post"""
    success = await post_repo.delete(post_id)
    if not success:
        raise HTTPException(status_code=404, detail="Post not found")
    return None

# Bulk Operations
@app.post("/users/bulk", response_model=List[UserResponse])
async def bulk_create_users(
    users_data: List[UserCreate],
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Bulk create users"""
    try:
        users = await user_repo.bulk_create(users_data)
        return [UserResponse(**user.model_dump()) for user in users]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Transaction Management Example
@app.post("/users/{user_id}/posts-with-transaction", response_model=List[PostResponse])
async def create_posts_with_transaction(
    user_id: int,
    posts_data: List[PostCreate],
    user_repo: UserRepository = Depends(get_user_repository),
    post_repo: PostRepository = Depends(get_post_repository),
    db: MockAsyncSession = Depends(get_db)
):
    """Create multiple posts in a single transaction"""
    # Validate user exists
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        async with db.begin():
            posts = []
            for post_data in posts_data:
                post_data.user_id = user_id
                post = await post_repo.create(post_data)
                posts.append(post)
            
            return [PostResponse(**post.model_dump()) for post in posts]
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Transaction failed: {str(e)}")

# Statistics and Health
@app.get("/stats")
async def get_stats(
    user_repo: UserRepository = Depends(get_user_repository),
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Get database statistics"""
    users = await user_repo.get_all()
    result = await post_repo.db.execute("SELECT * FROM posts")
    posts = result.scalars()
    
    return {
        "total_users": len(users),
        "total_posts": len(posts),
        "users_with_posts": len(set(post.user_id for post in posts)),
        "database_type": "mock_async"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "mock_async_session"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
