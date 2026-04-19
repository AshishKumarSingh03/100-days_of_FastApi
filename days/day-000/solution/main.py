from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

# Pydantic Models
class User(BaseModel):
    id: Optional[int] = None
    name: str
    email: str
    age: Optional[int] = None

class Item(BaseModel):
    id: Optional[int] = None
    name: str
    price: float
    description: Optional[str] = None
    tax: Optional[float] = None

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: Optional[int] = None

class ItemResponse(BaseModel):
    id: int
    name: str
    price: float
    description: Optional[str] = None
    tax: Optional[float] = None

# FastAPI App
app = FastAPI(
    title="FastAPI Learning App",
    description="A comprehensive FastAPI application for learning purposes",
    version="1.0.0"
)

# In-memory storage (simulating database)
users_db = []
items_db = []
next_user_id = 1
next_item_id = 1

# Root endpoints
@app.get("/")
async def root():
    """Root endpoint returning welcome message"""
    return {"message": "Hello World", "app": "FastAPI Learning App"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0"}

@app.get("/info")
async def app_info():
    """Application information endpoint"""
    return {
        "app": "FastAPI Learning App",
        "version": "1.0.0",
        "description": "A comprehensive FastAPI application for learning purposes",
        "endpoints": {
            "users": "/users/",
            "items": "/items/",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }

# User Management Endpoints
@app.get("/users/", response_model=List[UserResponse])
async def list_users(skip: int = 0, limit: int = 10):
    """List all users with pagination"""
    return users_db[skip:skip + limit]

@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user: User):
    """Create a new user"""
    global next_user_id
    
    # Check if email already exists
    if any(u.email == user.email for u in users_db):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user with ID
    new_user = User(
        id=next_user_id,
        name=user.name,
        email=user.email,
        age=user.age
    )
    users_db.append(new_user)
    next_user_id += 1
    
    return new_user

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """Get a specific user by ID"""
    if user_id < 1:
        raise HTTPException(status_code=404, detail="User not found")
    
    user = next((u for u in users_db if u.id == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

@app.put("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user: User):
    """Update an existing user"""
    if user_id < 1:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Find user index
    user_index = next((i for i, u in enumerate(users_db) if u.id == user_id), None)
    if user_index is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if email already exists (excluding current user)
    if any(u.email == user.email and u.id != user_id for u in users_db):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Update user
    updated_user = User(
        id=user_id,
        name=user.name,
        email=user.email,
        age=user.age
    )
    users_db[user_index] = updated_user
    
    return updated_user

@app.delete("/users/{user_id}")
async def delete_user(user_id: int):
    """Delete a user"""
    if user_id < 1:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_index = next((i for i, u in enumerate(users_db) if u.id == user_id), None)
    if user_index is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    deleted_user = users_db.pop(user_index)
    return {"message": f"User {deleted_user.name} deleted successfully"}

# Item Management Endpoints
@app.get("/items/", response_model=List[ItemResponse])
async def list_items(skip: int = 0, limit: int = 10, min_price: Optional[float] = None, max_price: Optional[float] = None):
    """List all items with pagination and price filtering"""
    items = items_db
    
    # Apply price filters
    if min_price is not None:
        items = [item for item in items if item.price >= min_price]
    if max_price is not None:
        items = [item for item in items if item.price <= max_price]
    
    return items[skip:skip + limit]

@app.post("/items/", response_model=Response, status_code=201)
async def create_item(item: Item):
    """Create a new item"""
    global next_item_id
    
    # Create new item with ID
    new_item = Item(
        id=next_item_id,
        name=item.name,
        price=item.price,
        description=item.description,
        tax=item.tax
    )
    items_db.append(new_item)
    next_item_id += 1
    
    return new_item

@app.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int):
    """Get a specific item by ID"""
    if item_id < 1:
        raise HTTPException(status_code=404, detail="Item not found")
    
    item = next((i for i in items_db if i.id == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    return item

@app.put("/items/{item_id}", response_model=ItemResponse)
async def update_item(item_id: int, item: Item):
    """Update an existing item"""
    if item_id < 1:
        raise HTTPException(status_code=404, detail="Item not found")
    
    item_index = next((i for i, i in enumerate(items_db) if i.id == item_id), None)
    if item_index is None:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Update item
    updated_item = Item(
        id=item_id,
        name=item.name,
        price=item.price,
        description=item.description,
        tax=item.tax
    )
    items_db[item_index] = updated_item
    
    return updated_item

@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    """Delete an item"""
    if item_id < 1:
        raise HTTPException(status_code=404, detail="Item not found")
    
    item_index = next((i for i, i in enumerate(items_db) if i.id == item_id), None)
    if item_index is None:
        raise HTTPException(status_code=404, detail="Item not found")
    
    deleted_item = items_db.pop(item_index)
    return {"message": f"Item {deleted_item.name} deleted successfully"}

# Utility endpoints
@app.get("/stats")
async def get_stats():
    """Get application statistics"""
    return {
        "total_users": len(users_db),
        "total_items": len(items_db),
        "next_user_id": next_user_id,
        "next_item_id": next_item_id
    }

# Add some sample data on startup
@app.on_event("startup")
async def startup_event():
    """Add sample data on application startup"""
    global users_db, items_db, next_user_id, next_item_id
    
    # Add sample users
    sample_users = [
        User(id=1, name="John Doe", email="john@example.com", age=30),
        User(id=2, name="Jane Smith", email="jane@example.com", age=25),
        User(id=3, name="Bob Johnson", email="bob@example.com", age=35)
    ]
    users_db.extend(sample_users)
    next_user_id = 4
    
    # Add sample items
    sample_items = [
        Item(id=1, name="Laptop", price=999.99, description="High-performance laptop", tax=99.99),
        Item(id=2, name="Mouse", price=29.99, description="Wireless mouse", tax=2.99),
        Item(id=3, name="Keyboard", price=79.99, description="Mechanical keyboard", tax=7.99)
    ]
    items_db.extend(sample_items)
    next_item_id = 4

# Run the application
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
