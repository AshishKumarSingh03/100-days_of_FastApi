"""
Example 3: Repository Pattern
Demonstrates repository pattern for clean database operations.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime

app = FastAPI()

# Mock async session
class MockAsyncSession:
    def __init__(self):
        self.users = {}
        self.posts = {}
        self.next_user_id = 1
        self.next_post_id = 1
    
    async def add(self, obj):
        if hasattr(obj, 'id'):
            if hasattr(obj, '__class__') and 'User' in str(obj.__class__):
                self.users[obj.id] = obj
            elif 'Post' in str(obj.__class__):
                self.posts[obj.id] = obj
    
    async def commit(self):
        pass
    
    async def refresh(self, obj):
        pass
    
    async def get(self, model, obj_id):
        if 'User' in str(model):
            return self.users.get(obj_id)
        elif 'Post' in str(model):
            return self.posts.get(obj_id)
        return None
    
    async def execute(self, query):
        class MockResult:
            def scalars(self):
                if 'users' in query.lower():
                    return list(self.users.values())
                elif 'posts' in query.lower():
                    return list(self.posts.values())
                return []
        return MockResult()
    
    async def delete(self, obj):
        if hasattr(obj, 'id'):
            if hasattr(obj, '__class__') and 'User' in str(obj.__class__):
                if obj.id in self.users:
                    del self.users[obj.id]
            elif 'Post' in str(obj.__class__):
                if obj.id in self.posts:
                    del self.posts[obj.id]

# Base repository class
class BaseRepository:
    """Base repository with common operations"""
    
    def __init__(self, db: MockAsyncSession, model_class):
        self.db = db
        self.model_class = model_class
    
    async def get_by_id(self, obj_id: int):
        """Get object by ID"""
        return await self.db.get(self.model_class, obj_id)
    
    async def get_all(self, skip: int = 0, limit: int = 10):
        """Get all objects with pagination"""
        result = await self.db.execute(f"SELECT * FROM {self.model_class.__name__.lower()}s")
        objects = result.scalars()
        return objects[skip:skip + limit]
    
    async def delete(self, obj_id: int) -> bool:
        """Delete object by ID"""
        obj = await self.get_by_id(obj_id)
        if not obj:
            return False
        
        await self.db.delete(obj)
        await self.db.commit()
        return True

# User repository
class UserRepository(BaseRepository):
    """Repository for User operations"""
    
    def __init__(self, db: MockAsyncSession):
        super().__init__(db, MockORMUser)
    
    async def create(self, user_data):
        """Create user"""
        user = MockORMUser(
            id=self.db.next_user_id,
            **user_data.model_dump()
        )
        await self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        self.db.next_user_id += 1
        return user
    
    async def update(self, user_id: int, user_update):
        """Update user"""
        user = await self.get_by_id(user_id)
        if not user:
            return None
        
        update_data = user_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        await self.db.commit()
        await self.db.refresh(user)
        return user
    
    async def get_by_email(self, email: str):
        """Get user by email"""
        result = await self.db.execute("SELECT * FROM users")
        users = result.scalars()
        return next((user for user in users if user.email == email), None)
    
    async def bulk_create(self, users_data):
        """Bulk create users"""
        users = []
        start_id = self.db.next_user_id
        
        for i, user_data in enumerate(users_data):
            user = MockORMUser(id=start_id + i, **user_data.model_dump())
            users.append(user)
            await self.db.add(user)
        
        await self.db.commit()
        self.db.next_user_id = start_id + len(users)
        return users

# Post repository
class PostRepository(BaseRepository):
    """Repository for Post operations"""
    
    def __init__(self, db: MockAsyncSession):
        super().__init__(db, MockORMPost)
    
    async def create(self, post_data):
        """Create post"""
        post = MockORMPost(
            id=self.db.next_post_id,
            **post_data.model_dump()
        )
        await self.db.add(post)
        await self.db.commit()
        await self.db.refresh(post)
        self.db.next_post_id += 1
        return post
    
    async def update(self, post_id: int, post_update):
        """Update post"""
        post = await self.get_by_id(post_id)
        if not post:
            return None
        
        update_data = post_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(post, field, value)
        
        await self.db.commit()
        await self.db.refresh(post)
        return post
    
    async def get_by_user(self, user_id: int):
        """Get posts by user"""
        result = await self.db.execute("SELECT * FROM posts")
        posts = result.scalars()
        return [post for post in posts if post.user_id == user_id]
    
    async def search(self, query: str):
        """Search posts by title or content"""
        result = await self.db.execute("SELECT * FROM posts")
        posts = result.scalars()
        query_lower = query.lower()
        
        return [
            post for post in posts
            if query_lower in post.title.lower() or query_lower in post.content.lower()
        ]

# Models
class UserBase(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    age: int = Field(..., ge=0, le=120)

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, ge=0, le=120)

class UserResponse(UserBase):
    id: int
    created_at: datetime

class PostBase(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)

class PostCreate(PostBase):
    user_id: int

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1)
    content: Optional[str] = Field(None, min_length=1)

class PostResponse(PostBase):
    id: int
    user_id: int
    created_at: datetime

# Mock ORM classes
class MockORMUser:
    def __init__(self, id: int, name: str, email: str, age: int):
        self.id = id
        self.name = name
        self.email = email
        self.age = age
        self.created_at = datetime.now()
    
    def model_dump(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "age": self.age,
            "created_at": self.created_at
        }

class MockORMPost:
    def __init__(self, id: int, title: str, content: str, user_id: int):
        self.id = id
        self.title = title
        self.content = content
        self.user_id = user_id
        self.created_at = datetime.now()
    
    def model_dump(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "user_id": self.user_id,
            "created_at": self.created_at
        }

# Database dependency
async def get_db():
    return MockAsyncSession()

# Repository dependencies
async def get_user_repository(db: MockAsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)

async def get_post_repository(db: MockAsyncSession = Depends(get_db)) -> PostRepository:
    return PostRepository(db)

# User endpoints using repository pattern
@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(
    user_data: UserCreate,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Create user using repository"""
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
    """List users using repository"""
    users = await user_repo.get_all(skip=skip, limit=limit)
    return [UserResponse(**user.model_dump()) for user in users]

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Get user by ID using repository"""
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**user.model_dump())

@app.get("/users/email/{email}", response_model=UserResponse)
async def get_user_by_email(
    email: str,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Get user by email using repository"""
    user = await user_repo.get_by_email(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**user.model_dump())

@app.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Update user using repository"""
    user = await user_repo.update(user_id, user_update)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**user.model_dump())

@app.delete("/users/{user_id}", status_code=204)
async def delete_user(
    user_id: int,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Delete user using repository"""
    success = await user_repo.delete(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return None

# Post endpoints using repository pattern
@app.post("/posts/", response_model=PostResponse, status_code=201)
async def create_post(
    post_data: PostCreate,
    user_repo: UserRepository = Depends(get_user_repository),
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Create post using repository"""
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
    """List posts using repository"""
    posts = await post_repo.get_all(skip=skip, limit=limit)
    return [PostResponse(**post.model_dump()) for post in posts]

@app.get("/posts/search/{query}", response_model=List[PostResponse])
async def search_posts(
    query: str,
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Search posts using repository"""
    posts = await post_repo.search(query)
    return [PostResponse(**post.model_dump()) for post in posts]

@app.get("/users/{user_id}/posts", response_model=List[PostResponse])
async def get_user_posts(
    user_id: int,
    user_repo: UserRepository = Depends(get_user_repository),
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Get user posts using repository"""
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    posts = await post_repo.get_by_user(user_id)
    return [PostResponse(**post.model_dump()) for post in posts]

# Bulk operations using repository
@app.post("/users/bulk", response_model=List[UserResponse])
async def bulk_create_users(
    users_data: List[UserCreate],
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Bulk create users using repository"""
    try:
        users = await user_repo.bulk_create(users_data)
        return [UserResponse(**user.model_dump()) for user in users]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Statistics using repositories
@app.get("/stats")
async def get_stats(
    user_repo: UserRepository = Depends(get_user_repository),
    post_repo: PostRepository = Depends(get_post_repository)
):
    """Get statistics using repositories"""
    users = await user_repo.get_all()
    posts = await post_repo.get_all()
    
    return {
        "total_users": len(users),
        "total_posts": len(posts),
        "users_with_posts": len(set(post.user_id for post in posts)),
        "repository_pattern": "active"
    }

# To run: uvicorn repository_pattern:app --reload
