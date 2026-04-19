"""
Example 2: Schema Inheritance Patterns
Demonstrates DRY principles with schema inheritance.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime

app = FastAPI()

# Base schema with common fields
class UserBase(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100)
    age: int = Field(..., ge=0, le=120)

# Create schema (inherits from base, adds password)
class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    confirm_password: str
    
    def validate_passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self

# Update schema (all fields optional)
class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    age: Optional[int] = Field(None, ge=0, le=120)

# Response schema (inherits from base, adds system fields)
class UserResponse(UserBase):
    id: int
    created_at: datetime
    is_active: bool = True

# Admin response (extends response with admin fields)
class UserAdminResponse(UserResponse):
    role: str = "user"
    last_login: Optional[datetime] = None

# Mock database
users_db = {}
next_id = 1

@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user_data: UserCreate):
    """Create user using inherited schema"""
    global next_id
    
    try:
        user_data.validate_passwords_match()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    user = {
        "id": next_id,
        **user_data.model_dump(exclude={"confirm_password"}),
        "created_at": datetime.now(),
        "is_active": True
    }
    
    users_db[next_id] = user
    next_id += 1
    
    return user

@app.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate):
    """Update user using optional schema"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update only provided fields
    update_data = user_update.model_dump(exclude_unset=True)
    user.update(update_data)
    
    return user

@app.get("/users/{user_id}/admin", response_model=UserAdminResponse)
async def get_user_admin(user_id: int):
    """Get user with admin information"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Convert to admin response
    admin_user = UserAdminResponse(**user)
    admin_user.role = "admin" if user_id == 1 else "user"
    
    return admin_user

# To run: uvicorn inheritance_patterns:app --reload
