"""
Example 5: Class-based Dependency
Demonstrates how to use classes as dependencies for more complex scenarios.
"""

from fastapi import FastAPI, Depends
from pydantic import BaseModel
from typing import Dict, List, Optional
import os

app = FastAPI()

# Settings class dependency
class Settings:
    def __init__(self):
        self.app_name = os.getenv("APP_NAME", "FastAPI App")
        self.version = os.getenv("APP_VERSION", "1.0.0")
        self.debug = os.getenv("DEBUG", "false").lower() == "true"
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./test.db")
        self.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")
    
    def get_database_config(self) -> Dict:
        return {
            "url": self.database_url,
            "echo": self.debug
        }

# Settings dependency function
async def get_settings() -> Settings:
    return Settings()

# Database service class
class DatabaseService:
    def __init__(self, settings: Settings = Depends(get_settings)):
        self.settings = settings
        self.connection = None
        self.connect()
    
    def connect(self):
        """Simulate database connection"""
        print(f"Connecting to database: {self.settings.database_url}")
        self.connection = f"Connected to {self.settings.database_url}"
    
    def disconnect(self):
        """Simulate database disconnection"""
        print("Disconnecting from database")
        self.connection = None
    
    def query(self, sql: str) -> List[Dict]:
        """Simulate database query"""
        print(f"Executing query: {sql}")
        return [{"id": 1, "name": "Sample Data"}]

# Database dependency
async def get_database(db_service: DatabaseService = Depends(DatabaseService)):
    try:
        yield db_service
    finally:
        db_service.disconnect()

# User service class
class UserService:
    def __init__(self, database: DatabaseService = Depends(get_database)):
        self.database = database
    
    def get_users(self) -> List[Dict]:
        """Get all users from database"""
        return self.database.query("SELECT * FROM users")
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        users = self.get_users()
        return next((user for user in users if user["id"] == user_id), None)

# User service dependency
async def get_user_service(user_service: UserService = Depends(UserService)):
    return user_service

# Cache service class
class CacheService:
    def __init__(self, settings: Settings = Depends(get_settings)):
        self.settings = settings
        self.cache = {}
        self.ttl = 300  # 5 minutes
    
    def get(self, key: str) -> Optional[any]:
        """Get value from cache"""
        return self.cache.get(key)
    
    def set(self, key: str, value: any) -> None:
        """Set value in cache"""
        self.cache[key] = value
    
    def clear(self) -> None:
        """Clear cache"""
        self.cache.clear()

# Cache dependency
async def get_cache(cache: CacheService = Depends(CacheService)):
    return cache

# Models
class User(BaseModel):
    id: int
    name: str

class SystemInfo(BaseModel):
    app_name: str
    version: str
    debug: bool
    database_status: str

# Endpoints using class-based dependencies
@app.get("/settings/", response_model=Dict)
async def get_app_settings(settings: Settings = Depends(get_settings)):
    """Get application settings"""
    return {
        "app_name": settings.app_name,
        "version": settings.version,
        "debug": settings.debug
    }

@app.get("/system/info", response_model=SystemInfo)
async def get_system_info(
    settings: Settings = Depends(get_settings),
    database: DatabaseService = Depends(get_database)
):
    """Get system information"""
    return SystemInfo(
        app_name=settings.app_name,
        version=settings.version,
        debug=settings.debug,
        database_status=database.connection
    )

@app.get("/users/", response_model=List[User])
async def list_users(user_service: UserService = Depends(get_user_service)):
    """List all users using user service"""
    users = user_service.get_users()
    return [User(id=user["id"], name=user["name"]) for user in users]

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int, user_service: UserService = Depends(get_user_service)):
    """Get user by ID using user service"""
    user = user_service.get_user_by_id(user_id)
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="User not found")
    return User(id=user["id"], name=user["name"])

@app.post("/cache/{key}")
async def set_cache_value(key: str, value: str, cache: CacheService = Depends(get_cache)):
    """Set value in cache"""
    cache.set(key, value)
    return {"message": f"Cache set for key: {key}"}

@app.get("/cache/{key}")
async def get_cache_value(key: str, cache: CacheService = Depends(get_cache)):
    """Get value from cache"""
    value = cache.get(key)
    if value is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Cache key not found")
    return {"key": key, "value": value}

@app.delete("/cache/")
async def clear_cache(cache: CacheService = Depends(get_cache)):
    """Clear all cache"""
    cache.clear()
    return {"message": "Cache cleared"}

# To run: uvicorn class_based_dependency:app --reload
