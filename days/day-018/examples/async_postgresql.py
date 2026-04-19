"""
Example 1: Async PostgreSQL Integration
Demonstrates basic async PostgreSQL operations with connection pooling.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import asyncio

app = FastAPI(title="Async PostgreSQL Integration")

# Models
class User(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

class UserCreate(BaseModel):
    username: str
    email: str

class ConnectionPoolStats(BaseModel):
    active_connections: int
    pool_size: int
    max_overflow: int
    total_requests: int

# Mock async PostgreSQL system
class AsyncPostgreSQLSystem:
    def __init__(self):
        self.users_db = {}
        self.next_user_id = 1
        
        # Connection pool settings
        self.pool_size = 10
        self.max_overflow = 20
        self.active_connections = 0
        self.total_requests = 0
        
        # Mock connection objects
        self.connections = []
    
    async def get_connection(self) -> str:
        """Get connection from pool"""
        self.total_requests += 1
        
        if self.active_connections < self.pool_size + self.max_overflow:
            connection_id = f"conn_{self.active_connections + 1}"
            self.connections.append(connection_id)
            self.active_connections += 1
            
            # Simulate connection establishment
            await asyncio.sleep(0.001)
            
            return connection_id
        else:
            raise HTTPException(status_code=503, detail="Connection pool exhausted")
    
    async def release_connection(self, connection_id: str):
        """Release connection back to pool"""
        if connection_id in self.connections:
            self.connections.remove(connection_id)
            self.active_connections -= 1
    
    async def execute_query(self, query: str, params: dict = None) -> List[dict]:
        """Execute query with connection from pool"""
        connection = await self.get_connection()
        
        try:
            # Simulate query execution
            await asyncio.sleep(0.01)
            
            if "INSERT" in query.upper():
                return await self._execute_insert(query, params)
            elif "SELECT" in query.upper():
                return await self._execute_select(query, params)
            else:
                return []
        
        finally:
            await self.release_connection(connection)
    
    async def _execute_insert(self, query: str, params: dict = None) -> List[dict]:
        """Execute INSERT query"""
        if "users" in query.lower():
            user_data = params or {}
            user = {
                "id": self.next_user_id,
                **user_data,
                "created_at": datetime.now()
            }
            self.users_db[self.next_user_id] = user
            self.next_user_id += 1
            
            return [{"id": user["id"], "created_at": user["created_at"]}]}
        
        return []
    
    async def _execute_select(self, query: str, params: dict = None) -> List[dict]:
        """Execute SELECT query"""
        if "users" in query.lower():
            if "WHERE id =" in query.lower():
                user_id = params.get("id") if params else None
                if user_id and user_id in self.users_db:
                    return [self.users_db[user_id]]
            elif "WHERE email =" in query.lower():
                email = params.get("email") if params else None
                for user in self.users_db.values():
                    if user["email"] == email:
                        return [user]
            else:
                return list(self.users_db.values())
        
        return []
    
    def get_pool_stats(self) -> ConnectionPoolStats:
        """Get connection pool statistics"""
        return ConnectionPoolStats(
            active_connections=self.active_connections,
            pool_size=self.pool_size,
            max_overflow=self.max_overflow,
            total_requests=self.total_requests
        )

# Initialize system
postgres_system = AsyncPostgreSQLSystem()

# Dependency
async def get_db():
    """Get database connection"""
    return postgres_system

# CRUD endpoints
@app.post("/users/", response_model=User, status_code=201)
async def create_user(user_data: UserCreate, db: AsyncPostgreSQLSystem = Depends(get_db)):
    """Create user with async PostgreSQL"""
    # Check if email exists
    existing = await db.execute_query(
        "SELECT * FROM users WHERE email = :email",
        {"email": user_data.email}
    )
    
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    # Insert user
    result = await db.execute_query(
        "INSERT INTO users (username, email) VALUES (:username, :email)",
        user_data.model_dump()
    )
    
    # Get created user
    user_id = result[0]["id"]
    users = await db.execute_query("SELECT * FROM users WHERE id = :id", {"id": user_id})
    
    return User(**users[0])

@app.get("/users/", response_model=List[User])
async def list_users(db: AsyncPostgreSQLSystem = Depends(get_db)):
    """List all users"""
    users = await db.execute_query("SELECT * FROM users")
    return [User(**user) for user in users]

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int, db: AsyncPostgreSQLSystem = Depends(get_db)):
    """Get user by ID"""
    users = await db.execute_query("SELECT * FROM users WHERE id = :id", {"id": user_id})
    
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(**users[0])

@app.get("/users/email/{email}", response_model=User)
async def get_user_by_email(email: str, db: AsyncPostgreSQLSystem = Depends(get_db)):
    """Get user by email"""
    users = await db.execute_query("SELECT * FROM users WHERE email = :email", {"email": email})
    
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(**users[0])

@app.get("/pool-stats", response_model=ConnectionPoolStats)
async def get_pool_stats(db: AsyncPostgreSQLSystem = Depends(get_db)):
    """Get connection pool statistics"""
    return db.get_pool_stats()

# Demo endpoints
@app.post("/demo/create-users")
async def create_demo_users(db: AsyncPostgreSQLSystem = Depends(get_db)):
    """Create demo users"""
    demo_users = [
        UserCreate(username="alice", email="alice@example.com"),
        UserCreate(username="bob", email="bob@example.com"),
        UserCreate(username="charlie", email="charlie@example.com")
    ]
    
    created_users = []
    for user_data in demo_users:
        try:
            user = await create_user(user_data, db)
            created_users.append(user)
        except HTTPException:
            pass  # User might already exist
    
    return {
        "message": f"Created {len(created_users)} demo users",
        "users": created_users
    }

@app.post("/demo/performance-test")
async def performance_test(db: AsyncPostgreSQLSystem = Depends(get_db)):
    """Test async performance"""
    start_time = datetime.now()
    
    # Execute multiple queries concurrently
    tasks = []
    for i in range(10):
        task = db.execute_query("SELECT * FROM users")
        tasks.append(task)
    
    results = await asyncio.gather(*tasks)
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds() * 1000
    
    stats = db.get_pool_stats()
    
    return {
        "performance_test": {
            "concurrent_queries": 10,
            "duration_ms": duration,
            "queries_per_second": (10 / duration) * 1000
        },
        "pool_stats": stats.model_dump()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Async PostgreSQL Integration",
        "features": [
            "Async database operations",
            "Connection pooling",
            "Concurrent query execution",
            "Resource management"
        ],
        "endpoints": {
            "create_user": "/users/",
            "list_users": "/users/",
            "get_user": "/users/{user_id}",
            "get_user_by_email": "/users/email/{email}",
            "pool_stats": "/pool-stats",
            "demo": {
                "create_users": "/demo/create-users",
                "performance_test": "/demo/performance-test"
            }
        },
        "connection_pool": {
            "pool_size": 10,
            "max_overflow": 20,
            "async_operations": True
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
