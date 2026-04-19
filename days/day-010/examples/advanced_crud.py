"""
Example 2: Advanced CRUD with Validation and Pagination
Demonstrates advanced CRUD patterns with validation, pagination, and search.
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional

app = FastAPI()

# Models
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

class UserResponse(UserBase):
    id: int

class UserSummary(BaseModel):
    id: int
    name: str
    email: str

# In-memory database
users_db = {}
next_id = 1

# Pagination helper
def paginate(items: List, skip: int, limit: int) -> List:
    """Paginate a list"""
    return items[skip:skip + limit]

# Search helper
def search_users(users: List, term: str) -> List:
    """Search users by name or email"""
    if not term:
        return users
    
    term = term.lower()
    return [
        user for user in users
        if term in user["name"].lower() or term in user["email"].lower()
    ]

# CREATE with validation
@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate):
    """Create user with validation"""
    global next_id
    
    # Check for duplicate email
    for existing_user in users_db.values():
        if existing_user["email"] == user.email:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = {
        "id": next_id,
        **user.model_dump()
    }
    users_db[next_id] = new_user
    next_id += 1
    
    return new_user

# READ with pagination and search
@app.get("/users/", response_model=List[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(10, ge=1, le=100, description="Number of users to return"),
    search: Optional[str] = Query(None, description="Search term for name/email"),
    sort_by: Optional[str] = Query("name", description="Sort field"),
    order: Optional[str] = Query("asc", regex="^(asc|desc)$", description="Sort order")
):
    """List users with pagination, search, and sorting"""
    users = list(users_db.values())
    
    # Apply search
    users = search_users(users, search)
    
    # Apply sorting
    if sort_by in ["name", "email", "age"]:
        reverse = order == "desc"
        users.sort(key=lambda x: x[sort_by], reverse=reverse)
    
    # Apply pagination
    return paginate(users, skip, limit)

# READ with different response models
@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """Get full user details"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.get("/users/{user_id}/summary", response_model=UserSummary)
async def get_user_summary(user_id: int):
    """Get user summary (less data)"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"]
    }

# UPDATE with partial updates
@app.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate):
    """Partially update user"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get only provided fields
    update_data = user_update.model_dump(exclude_unset=True)
    
    # Check for duplicate email if updating
    if "email" in update_data:
        for existing_user in users_db.values():
            if existing_user["email"] == update_data["email"] and existing_user["id"] != user_id:
                raise HTTPException(status_code=400, detail="Email already registered")
    
    # Update user
    user.update(update_data)
    return user

# DELETE with confirmation
@app.delete("/users/{user_id}")
async def delete_user(user_id: int):
    """Delete user and return confirmation"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    del users_db[user_id]
    return {
        "message": f"User {user['name']} deleted successfully",
        "deleted_user": user
    }

# Bulk operations
@app.post("/users/bulk", response_model=List[UserResponse])
async def create_users_bulk(users: List[UserCreate]):
    """Create multiple users at once"""
    global next_id
    created_users = []
    
    for user in users:
        # Check for duplicate email
        if any(u["email"] == user.email for u in users_db.values()):
            continue  # Skip duplicate
        
        new_user = {
            "id": next_id,
            **user.model_dump()
        }
        users_db[next_id] = new_user
        created_users.append(new_user)
        next_id += 1
    
    return created_users

# Statistics
@app.get("/users/stats")
async def get_user_stats():
    """Get user statistics"""
    users = list(users_db.values())
    
    if not users:
        return {"total_users": 0, "average_age": 0}
    
    total_users = len(users)
    average_age = sum(user["age"] for user in users) / total_users
    
    return {
        "total_users": total_users,
        "average_age": round(average_age, 1),
        "age_distribution": {
            "0-20": len([u for u in users if u["age"] <= 20]),
            "21-40": len([u for u in users if 21 <= u["age"] <= 40]),
            "41-60": len([u for u in users if 41 <= u["age"] <= 60]),
            "60+": len([u for u in users if u["age"] > 60])
        }
    }

# To run: uvicorn advanced_crud:app --reload
