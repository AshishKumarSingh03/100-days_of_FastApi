"""
Example 1: Basic CRUD Operations
Demonstrates fundamental Create, Read, Update, Delete operations with async database.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime

app = FastAPI()

# Mock async session
class MockAsyncSession:
    def __init__(self):
        self.users = {}
        self.next_id = 1
    
    async def add(self, user):
        self.users[user.id] = user
    
    async def commit(self):
        pass
    
    async def refresh(self, user):
        pass
    
    async def get(self, model, user_id):
        return self.users.get(user_id)
    
    async def execute(self, query):
        class MockResult:
            def scalars(self):
                return list(self.users.values())
        return MockResult()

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

# Mock ORM User
class MockORMUser:
    def __init__(self, id: int, name: str, email: str, age: int):
        self.id = id
        self.name = name
        self.email = email
        self.age = age
        self.created_at = datetime.now()

# Database dependency
async def get_db():
    return MockAsyncSession()

# CRUD operations
@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user_data: UserCreate, db: MockAsyncSession = Depends(get_db)):
    """Create user"""
    user = MockORMUser(
        id=db.next_id,
        **user_data.model_dump()
    )
    
    await db.add(user)
    await db.commit()
    await db.refresh(user)
    
    db.next_id += 1
    return user

@app.get("/users/", response_model=List[UserResponse])
async def list_users(db: MockAsyncSession = Depends(get_db)):
    """List all users"""
    result = await db.execute("SELECT * FROM users")
    users = result.scalars()
    return users

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: MockAsyncSession = Depends(get_db)):
    """Get user by ID"""
    user = await db.get(MockORMUser, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate, db: MockAsyncSession = Depends(get_db)):
    """Update user"""
    user = await db.get(MockORMUser, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    await db.commit()
    await db.refresh(user)
    return user

@app.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int, db: MockAsyncSession = Depends(get_db)):
    """Delete user"""
    user = await db.get(MockORMUser, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    del db.users[user_id]
    await db.commit()
    return None

# To run: uvicorn basic_crud:app --reload
