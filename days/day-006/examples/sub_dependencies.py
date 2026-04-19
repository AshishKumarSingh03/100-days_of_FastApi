"""
Example 4: Sub-dependencies
Demonstrates how to create dependency chains where dependencies depend on other dependencies.
"""

from fastapi import FastAPI, Depends
from pydantic import BaseModel
from typing import List, Dict

app = FastAPI()

# Level 1: Basic database dependency
async def get_db():
    """Create database connection"""
    print("Database connection established")
    return {"connection": "db_connection", "data": {}}

# Level 2: User collection dependency (depends on database)
async def get_user_collection(db: Dict = Depends(get_db)):
    """Get user collection from database"""
    print("User collection accessed")
    # Mock user data
    users = [
        {"id": 1, "name": "John", "email": "john@example.com"},
        {"id": 2, "name": "Jane", "email": "jane@example.com"}
    ]
    return {"users": users, "db": db}

# Level 3: Current user dependency (depends on user collection)
async def get_current_user(user_collection: Dict = Depends(get_user_collection)):
    """Get current user from collection"""
    print("Current user retrieved")
    # In real app, this would use authentication
    return user_collection["users"][0]  # Return first user as current

# Level 4: User profile dependency (depends on current user)
async def get_user_profile(current_user: Dict = Depends(get_current_user)):
    """Get user profile with additional info"""
    print("User profile built")
    return {
        "user": current_user,
        "profile": {
            "bio": f"{current_user['name']}'s bio",
            "avatar": f"avatar_{current_user['id']}.jpg"
        }
    }

# Models
class User(BaseModel):
    id: int
    name: str
    email: str

class UserProfile(BaseModel):
    user: User
    profile: Dict

# Endpoints using different levels of dependency chain
@app.get("/db-status")
async def get_db_status(db: Dict = Depends(get_db)):
    """Use level 1 dependency only"""
    return {"status": "connected", "connection": db["connection"]}

@app.get("/users/", response_model=List[User])
async def list_users(user_collection: Dict = Depends(get_user_collection)):
    """Use level 2 dependency"""
    return user_collection["users"]

@app.get("/users/me", response_model=User)
async def get_me(current_user: Dict = Depends(get_current_user)):
    """Use level 3 dependency"""
    return current_user

@app.get("/users/me/profile", response_model=UserProfile)
async def get_my_profile(profile: Dict = Depends(get_user_profile)):
    """Use level 4 dependency (full chain)"""
    return profile

# Complex dependency chain with multiple branches
async def get_settings():
    """Settings dependency"""
    return {"app_name": "My API", "version": "1.0.0"}

async def get_logger(settings: Dict = Depends(get_settings)):
    """Logger dependency (depends on settings)"""
    return {"name": f"{settings['app_name']}_logger", "level": "INFO"}

async def get_api_client(settings: Dict = Depends(get_settings)):
    """API client dependency (also depends on settings)"""
    return {"base_url": "https://api.example.com", "version": settings["version"]}

async def get_service_with_logging(
    api_client: Dict = Depends(get_api_client),
    logger: Dict = Depends(get_logger)
):
    """Service that uses both API client and logger"""
    return {
        "client": api_client,
        "logger": logger,
        "service_name": "main_service"
    }

@app.get("/service-info")
async def get_service_info(service: Dict = Depends(get_service_with_logging)):
    """Endpoint using complex dependency tree"""
    return service

# Demonstrate dependency caching
class Counter:
    def __init__(self):
        self.count = 0

# This will be cached per request
async def get_counter():
    return Counter()

async def increment_counter(counter: Counter = Depends(get_counter)):
    counter.count += 1
    return counter

@app.get("/counter")
async def get_counter_value(counter: Counter = Depends(increment_counter)):
    """Shows dependency caching - counter increments once per request"""
    return {"count": counter.count}

# To run: uvicorn sub_dependencies:app --reload
