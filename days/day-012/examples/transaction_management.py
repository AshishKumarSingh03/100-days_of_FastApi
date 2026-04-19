"""
Example 2: Transaction Management
Demonstrates how to handle transactions for atomic operations.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime

app = FastAPI()

# Mock async session with transaction support
class MockAsyncSession:
    def __init__(self):
        self.users = {}
        self.posts = {}
        self.next_user_id = 1
        self.next_post_id = 1
        self._in_transaction = False
        self._transaction_data = {}
    
    async def begin(self):
        """Begin transaction"""
        self._in_transaction = True
        self._transaction_data = {
            'users': self.users.copy(),
            'posts': self.posts.copy(),
            'next_user_id': self.next_user_id,
            'next_post_id': self.next_post_id
        }
    
    async def commit(self):
        """Commit transaction"""
        self._in_transaction = False
        self._transaction_data = {}
    
    async def rollback(self):
        """Rollback transaction"""
        if self._in_transaction:
            self.users = self._transaction_data['users']
            self.posts = self._transaction_data['posts']
            self.next_user_id = self._transaction_data['next_user_id']
            self.next_post_id = self._transaction_data['next_post_id']
            self._in_transaction = False
    
    async def add(self, obj):
        """Add object to session"""
        if hasattr(obj, 'id'):
            if hasattr(obj, '__class__') and 'User' in str(obj.__class__):
                self.users[obj.id] = obj
            elif 'Post' in str(obj.__class__):
                self.posts[obj.id] = obj
    
    async def commit(self):
        """Commit changes"""
        pass
    
    async def get(self, model, obj_id):
        """Get object by ID"""
        if 'User' in str(model):
            return self.users.get(obj_id)
        elif 'Post' in str(model):
            return self.posts.get(obj_id)
        return None
    
    async def __aenter__(self):
        """Async context manager entry"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if exc_type:
            await self.rollback()
        else:
            await self.commit()

# Models
class UserBase(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    age: int = Field(..., ge=0, le=120)

class UserCreate(UserBase):
    pass

class PostBase(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)

class PostCreate(PostBase):
    user_id: int

class UserResponse(UserBase):
    id: int
    created_at: datetime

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

class MockORMPost:
    def __init__(self, id: int, title: str, content: str, user_id: int):
        self.id = id
        self.title = title
        self.content = content
        self.user_id = user_id
        self.created_at = datetime.now()

# Database dependency
async def get_db():
    return MockAsyncSession()

# Transaction-based operations
@app.post("/users-with-posts/{user_id}", response_model=dict)
async def create_user_with_posts(
    user_id: int,
    user_data: UserCreate,
    posts_data: List[PostCreate],
    db: MockAsyncSession = Depends(get_db)
):
    """Create user and posts in a single transaction"""
    try:
        async with db.begin():
            # Create user
            user = MockORMUser(
                id=db.next_user_id,
                **user_data.model_dump()
            )
            await db.add(user)
            db.next_user_id += 1
            
            # Create posts
            posts = []
            for post_data in posts_data:
                post = MockORMPost(
                    id=db.next_post_id,
                    title=post_data.title,
                    content=post_data.content,
                    user_id=user.id
                )
                await db.add(post)
                posts.append(post)
                db.next_post_id += 1
            
            return {
                "message": "User and posts created successfully",
                "user": UserResponse(**user.__dict__),
                "posts": [PostResponse(**post.__dict__) for post in posts]
            }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Transaction failed: {str(e)}")

@app.post("/transfer-posts", response_model=dict)
async def transfer_posts(
    from_user_id: int,
    to_user_id: int,
    post_ids: List[int],
    db: MockAsyncSession = Depends(get_db)
):
    """Transfer posts between users in a transaction"""
    try:
        async with db.begin():
            # Validate users exist
            from_user = await db.get(MockORMUser, from_user_id)
            to_user = await db.get(MockORMUser, to_user_id)
            
            if not from_user:
                raise HTTPException(status_code=404, detail="Source user not found")
            if not to_user:
                raise HTTPException(status_code=404, detail="Target user not found")
            
            # Transfer posts
            transferred_posts = []
            for post_id in post_ids:
                post = await db.get(MockORMPost, post_id)
                if not post:
                    raise HTTPException(status_code=404, detail=f"Post {post_id} not found")
                
                if post.user_id != from_user_id:
                    raise HTTPException(status_code=400, detail=f"Post {post_id} doesn't belong to source user")
                
                # Transfer post
                post.user_id = to_user_id
                transferred_posts.append(post)
            
            return {
                "message": f"Transferred {len(transferred_posts)} posts from user {from_user_id} to user {to_user_id}",
                "transferred_posts": [PostResponse(**post.__dict__) for post in transferred_posts]
            }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Transaction failed: {str(e)}")

@app.post("/bulk-create-with-validation", response_model=dict)
async def bulk_create_with_validation(
    users_data: List[UserCreate],
    posts_data: List[PostCreate],
    db: MockAsyncSession = Depends(get_db)
):
    """Bulk create users and posts with validation in transaction"""
    try:
        async with db.begin():
            # Validate all posts reference existing users
            user_ids = set()
            users = []
            
            # Create users first
            for user_data in users_data:
                user = MockORMUser(
                    id=db.next_user_id,
                    **user_data.model_dump()
                )
                await db.add(user)
                user_ids.add(user.id)
                users.append(user)
                db.next_user_id += 1
            
            # Create posts with validation
            posts = []
            for post_data in posts_data:
                if post_data.user_id not in user_ids:
                    raise HTTPException(status_code=400, detail=f"User {post_data.user_id} not found")
                
                post = MockORMPost(
                    id=db.next_post_id,
                    title=post_data.title,
                    content=post_data.content,
                    user_id=post_data.user_id
                )
                await db.add(post)
                posts.append(post)
                db.next_post_id += 1
            
            return {
                "message": "Bulk creation successful",
                "users_created": len(users),
                "posts_created": len(posts),
                "users": [UserResponse(**user.__dict__) for user in users],
                "posts": [PostResponse(**post.__dict__) for post in posts]
            }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Transaction failed: {str(e)}")

@app.post("/simulate-transaction-failure")
async def simulate_transaction_failure(
    user_data: UserCreate,
    should_fail: bool = False,
    db: MockAsyncSession = Depends(get_db)
):
    """Demonstrate transaction rollback on failure"""
    try:
        async with db.begin():
            # Create user
            user = MockORMUser(
                id=db.next_user_id,
                **user_data.model_dump()
            )
            await db.add(user)
            db.next_user_id += 1
            
            # Simulate failure
            if should_fail:
                raise ValueError("Simulated failure!")
            
            return {
                "message": "Transaction completed successfully",
                "user": UserResponse(**user.__dict__)
            }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Transaction rolled back: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

@app.get("/transaction-status")
async def get_transaction_status(db: MockAsyncSession = Depends(get_db)):
    """Get current database state"""
    return {
        "total_users": len(db.users),
        "total_posts": len(db.posts),
        "next_user_id": db.next_user_id,
        "next_post_id": db.next_post_id,
        "in_transaction": db._in_transaction
    }

# To run: uvicorn transaction_management:app --reload
