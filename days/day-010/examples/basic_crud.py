"""
Example 1: Basic CRUD Operations
Demonstrates fundamental Create, Read, Update, Delete operations.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

# Models
class User(BaseModel):
    id: Optional[int] = None
    name: str
    email: str
    age: int

# In-memory database
users_db = []
next_id = 1

# CREATE
@app.post("/users/", response_model=User, status_code=201)
async def create_user(user: User):
    """Create a new user"""
    global next_id
    user.id = next_id
    users_db.append(user.model_dump())
    next_id += 1
    return user

# READ - All
@app.get("/users/", response_model=List[User])
async def list_users():
    """List all users"""
    return users_db

# READ - Single
@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int):
    """Get user by ID"""
    user = next((u for u in users_db if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# UPDATE
@app.put("/users/{user_id}", response_model=User)
async def update_user(user_id: int, user: User):
    """Update user completely"""
    index = next((i for i, u in enumerate(users_db) if u["id"] == user_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.id = user_id
    users_db[index] = user.model_dump()
    return user

# DELETE
@app.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int):
    """Delete user"""
    index = next((i for i, u in enumerate(users_db) if u["id"] == user_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    users_db.pop(index)
    return None

# To run: uvicorn basic_crud:app --reload
