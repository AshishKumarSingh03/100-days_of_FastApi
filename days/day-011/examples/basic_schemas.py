"""
Example 1: Basic Pydantic Schemas
Demonstrates fundamental schema patterns and ORM integration.
"""

from fastapi import FastAPI
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import List, Optional
from datetime import datetime

app = FastAPI()

# Mock ORM class (simulating SQLAlchemy)
class MockORMUser:
    def __init__(self, id: int, email: str, name: str, password_hash: str):
        self.id = id
        self.email = email
        self.name = name
        self.password_hash = password_hash  # Sensitive field
        self.created_at = datetime.now()

# Pydantic schemas
class UserBase(BaseModel):
    """Base schema with common fields"""
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100)

class UserCreate(UserBase):
    """Schema for user creation"""
    password: str = Field(..., min_length=8)
    confirm_password: str

class UserResponse(UserBase):
    """Schema for user response (excludes password)"""
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# In-memory database
users_db = {}
next_id = 1

@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate):
    """Create user with schema validation"""
    global next_id
    
    if user.password != user.confirm_password:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Passwords don't match")
    
    # Create ORM user
    orm_user = MockORMUser(
        id=next_id,
        email=user.email,
        name=user.name,
        password_hash=f"hashed_{user.password}"
    )
    
    users_db[next_id] = orm_user
    next_id += 1
    
    # Convert to response schema (excludes password_hash automatically)
    return UserResponse.model_validate(orm_user)

@app.get("/users/", response_model=List[UserResponse])
async def list_users():
    """List users with schema transformation"""
    return [UserResponse.model_validate(user) for user in users_db.values()]

# To run: uvicorn basic_schemas:app --reload
