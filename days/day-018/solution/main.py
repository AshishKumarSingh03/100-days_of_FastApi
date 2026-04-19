"""
Day 018 Solution: PostgreSQL Integration & Optimization Basics
Demonstrates PostgreSQL integration, connection pooling, and optimization techniques.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="PostgreSQL Integration & Optimization",
    description="Advanced PostgreSQL integration with connection pooling and optimization",
    version="1.0.0"
)

# Enums
class QueryType(str, Enum):
    SELECT = "SELECT"
    INSERT = "INSERT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    EXPLAIN = "EXPLAIN"

class IndexType(str, Enum):
    BTREE = "btree"
    HASH = "hash"
    GIN = "gin"
    GIST = "gist"
    BRIN = "brin"

# Pydantic Models
class User(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    bio: Optional[str] = None
    is_active: bool = True
    created_at: datetime

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=5, max_length=100)
    full_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[str] = Field(None, min_length=5, max_length=100)
    full_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)
    is_active: Optional[bool] = None

class Post(BaseModel):
    id: int
    title: str
    content: str
    user_id: int
    tags: List[str] = []
    metadata: Dict[str, Any] = {}
    is_published: bool = False
    created_at: datetime
    updated_at: datetime

class PostCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    user_id: int
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None
    is_published: Optional[bool] = None

class IndexDefinition(BaseModel):
    name: str
    table_name: str
    columns: List[str]
    index_type: IndexType = IndexType.BTREE
    unique: bool = False
    partial: Optional[str] = None

class QueryPlan(BaseModel):
    query: str
    execution_time_ms: float
    planning_time_ms: float
    total_cost: float
    rows_estimated: int
    rows_actual: int
    plan_details: List[Dict[str, Any]]

class ConnectionPoolStats(BaseModel):
    pool_size: int
    max_overflow: int
    current_connections: int
    available_connections: int
    total_requests: int
    failed_requests: int

# Mock PostgreSQL System
class MockPostgreSQLSystem:
    def __init__(self):
        self.users_db = {}
        self.posts_db = {}
        self.next_user_id = 1
        self.next_post_id = 1
        
        # Connection pool simulation
        self.pool_size = 10
        self.max_overflow = 20
        self.current_connections = 0
        self.total_requests = 0
        self.failed_requests = 0
        
        # Indexes
        self.indexes = {
            "ix_users_email": IndexDefinition(
                name="ix_users_email",
                table_name="users",
                columns=["email"],
                unique=True
            ),
            "ix_users_username": IndexDefinition(
                name="ix_users_username",
                table_name="users",
                columns=["username"],
                unique=True
            ),
            "ix_posts_user_id": IndexDefinition(
                name="ix_posts_user_id",
                table_name="posts",
                columns=["user_id"]
            ),
            "ix_posts_created_at": IndexDefinition(
                name="ix_posts_created_at",
                table_name="posts",
                columns=["created_at"]
            ),
            "ix_posts_tags": IndexDefinition(
                name="ix_posts_tags",
                table_name="posts",
                columns=["tags"],
                index_type=IndexType.GIN
            )
        }
    
    async def get_connection(self) -> str:
        """Get connection from pool"""
        self.total_requests += 1
        
        if self.current_connections < self.pool_size + self.max_overflow:
            self.current_connections += 1
            return f"connection_{self.current_connections}"
        else:
            self.failed_requests += 1
            raise HTTPException(status_code=503, detail="Connection pool exhausted")
    
    async def release_connection(self, connection: str):
        """Release connection back to pool"""
        self.current_connections = max(0, self.current_connections - 1)
    
    async def execute_query(self, query: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Execute SQL query (mock)"""
        connection = await self.get_connection()
        
        try:
            # Simulate query execution
            await asyncio.sleep(0.01)  # Simulate network latency
            
            if "SELECT" in query.upper():
                return await self._execute_select(query, params)
            elif "INSERT" in query.upper():
                return await self._execute_insert(query, params)
            elif "UPDATE" in query.upper():
                return await self._execute_update(query, params)
            elif "DELETE" in query.upper():
                return await self._execute_delete(query, params)
            elif "EXPLAIN" in query.upper():
                return await self._execute_explain(query, params)
            else:
                return []
        
        finally:
            await self.release_connection(connection)
    
    async def _execute_select(self, query: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Execute SELECT query"""
        if "users" in query.lower():
            if "WHERE email =" in query.lower():
                # Find user by email (uses index)
                email = params.get("email") if params else None
                for user in self.users_db.values():
                    if user["email"] == email:
                        return [user]
            elif "WHERE username =" in query.lower():
                # Find user by username (uses index)
                username = params.get("username") if params else None
                for user in self.users_db.values():
                    if user["username"] == username:
                        return [user]
            elif "ORDER BY created_at DESC" in query.lower():
                # Get users ordered by creation date
                return sorted(self.users_db.values(), key=lambda x: x["created_at"], reverse=True)
            else:
                # Get all users
                return list(self.users_db.values())
        
        elif "posts" in query.lower():
            if "WHERE user_id =" in query.lower():
                # Get posts by user (uses index)
                user_id = params.get("user_id") if params else None
                posts = [post for post in self.posts_db.values() if post["user_id"] == user_id]
                return sorted(posts, key=lambda x: x["created_at"], reverse=True)
            elif "WHERE tags @>" in query.lower():
                # Get posts by tags (uses GIN index)
                tags = params.get("tags") if params else []
                posts = []
                for post in self.posts_db.values():
                    if any(tag in post["tags"] for tag in tags):
                        posts.append(post)
                return posts
            else:
                # Get all posts
                return list(self.posts_db.values())
        
        return []
    
    async def _execute_insert(self, query: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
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
        
        elif "posts" in query.lower():
            post_data = params or {}
            post = {
                "id": self.next_post_id,
                **post_data,
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            self.posts_db[self.next_post_id] = post
            self.next_post_id += 1
            return [{"id": post["id"], "created_at": post["created_at"]}]}
        
        return []
    
    async def _execute_update(self, query: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Execute UPDATE query"""
        if "users" in query.lower():
            user_id = params.get("id") if params else None
            if user_id and user_id in self.users_db:
                # Update user
                for key, value in params.items():
                    if key != "id":
                        self.users_db[user_id][key] = value
                self.users_db[user_id]["updated_at"] = datetime.now()
                return [{"id": user_id, "updated_at": self.users_db[user_id]["updated_at"]}]}
        
        elif "posts" in query.lower():
            post_id = params.get("id") if params else None
            if post_id and post_id in self.posts_db:
                # Update post
                for key, value in params.items():
                    if key != "id":
                        self.posts_db[post_id][key] = value
                self.posts_db[post_id]["updated_at"] = datetime.now()
                return [{"id": post_id, "updated_at": self.posts_db[post_id]["updated_at"]}]}
        
        return []
    
    async def _execute_delete(self, query: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Execute DELETE query"""
        if "users" in query.lower():
            user_id = params.get("id") if params else None
            if user_id and user_id in self.users_db:
                # Delete user and their posts
                del self.users_db[user_id]
                posts_to_delete = [pid for pid, post in self.posts_db.items() if post["user_id"] == user_id]
                for pid in posts_to_delete:
                    del self.posts_db[pid]
                return [{"id": user_id, "deleted": True}]}
        
        elif "posts" in query.lower():
            post_id = params.get("id") if params else None
            if post_id and post_id in self.posts_db:
                del self.posts_db[post_id]
                return [{"id": post_id, "deleted": True}]}
        
        return []
    
    async def _execute_explain(self, query: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Execute EXPLAIN ANALYZE query"""
        # Mock query plan analysis
        execution_time = 0.5 + len(self.users_db) * 0.001  # Simulate execution time
        planning_time = 0.1
        
        plan_details = []
        
        if "users" in query.lower() and "WHERE email =" in query.lower():
            plan_details.append({
                "node_type": "Index Scan",
                "index_name": "ix_users_email",
                "cost": 1.5,
                "rows": 1
            })
        elif "users" in query.lower() and "ORDER BY created_at" in query.lower():
            plan_details.append({
                "node_type": "Index Scan",
                "index_name": "ix_users_created_at",
                "cost": 10.0,
                "rows": len(self.users_db)
            })
        else:
            plan_details.append({
                "node_type": "Seq Scan",
                "table_name": "users",
                "cost": 100.0,
                "rows": len(self.users_db)
            })
        
        return [{
            "query": query,
            "execution_time_ms": execution_time * 1000,
            "planning_time_ms": planning_time * 1000,
            "total_cost": sum(detail["cost"] for detail in plan_details),
            "rows_estimated": sum(detail["rows"] for detail in plan_details),
            "rows_actual": len(self.users_db),
            "plan_details": plan_details
        }]
    
    async def create_index(self, index_def: IndexDefinition) -> bool:
        """Create index"""
        self.indexes[index_def.name] = index_def
        return True
    
    async def drop_index(self, index_name: str) -> bool:
        """Drop index"""
        if index_name in self.indexes:
            del self.indexes[index_name]
            return True
        return False
    
    def get_connection_pool_stats(self) -> ConnectionPoolStats:
        """Get connection pool statistics"""
        return ConnectionPoolStats(
            pool_size=self.pool_size,
            max_overflow=self.max_overflow,
            current_connections=self.current_connections,
            available_connections=self.pool_size - self.current_connections,
            total_requests=self.total_requests,
            failed_requests=self.failed_requests
        )
    
    def list_indexes(self) -> List[IndexDefinition]:
        """List all indexes"""
        return list(self.indexes.values())

# Initialize PostgreSQL system
postgres_system = MockPostgreSQLSystem()

# Database dependency
async def get_db():
    """Get database connection"""
    return postgres_system

# CRUD Operations
@app.post("/users/", response_model=User, status_code=201)
async def create_user(user_data: UserCreate, db: MockPostgreSQLSystem = Depends(get_db)):
    """Create user with PostgreSQL"""
    # Check if email already exists
    existing_users = await db.execute_query(
        "SELECT * FROM users WHERE email = :email",
        {"email": user_data.email}
    )
    
    if existing_users:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    result = await db.execute_query(
        "INSERT INTO users (username, email, full_name, bio, is_active) VALUES (:username, :email, :full_name, :bio, :is_active)",
        user_data.model_dump()
    )
    
    # Get created user
    user_id = result[0]["id"]
    users = await db.execute_query("SELECT * FROM users WHERE id = :id", {"id": user_id})
    
    return User(**users[0])

@app.get("/users/", response_model=List[User])
async def list_users(skip: int = 0, limit: int = 10, db: MockPostgreSQLSystem = Depends(get_db)):
    """List users with pagination"""
    users = await db.execute_query(
        "SELECT * FROM users ORDER BY created_at DESC LIMIT :limit OFFSET :skip",
        {"limit": limit, "skip": skip}
    )
    
    return [User(**user) for user in users]

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int, db: MockPostgreSQLSystem = Depends(get_db)):
    """Get user by ID"""
    users = await db.execute_query("SELECT * FROM users WHERE id = :id", {"id": user_id})
    
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(**users[0])

@app.get("/users/email/{email}", response_model=User)
async def get_user_by_email(email: str, db: MockPostgreSQLSystem = Depends(get_db)):
    """Get user by email (uses index)"""
    users = await db.execute_query(
        "SELECT * FROM users WHERE email = :email",
        {"email": email}
    )
    
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(**users[0])

@app.patch("/users/{user_id}", response_model=User)
async def update_user(user_id: int, user_update: UserUpdate, db: MockPostgreSQLSystem = Depends(get_db)):
    """Update user"""
    update_data = user_update.model_dump(exclude_unset=True)
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    update_data["id"] = user_id
    result = await db.execute_query(
        "UPDATE users SET username = :username, email = :email, full_name = :full_name, bio = :bio, is_active = :is_active WHERE id = :id",
        update_data
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get updated user
    users = await db.execute_query("SELECT * FROM users WHERE id = :id", {"id": user_id})
    return User(**users[0])

@app.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int, db: MockPostgreSQLSystem = Depends(get_db)):
    """Delete user"""
    result = await db.execute_query("DELETE FROM users WHERE id = :id", {"id": user_id})
    
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    
    return None

# Post operations
@app.post("/posts/", response_model=Post, status_code=201)
async def create_post(post_data: PostCreate, db: MockPostgreSQLSystem = Depends(get_db)):
    """Create post with PostgreSQL features"""
    # Validate user exists
    users = await db.execute_query("SELECT * FROM users WHERE id = :id", {"id": post_data.user_id})
    if not users:
        raise HTTPException(status_code=400, detail="User not found")
    
    # Create post
    result = await db.execute_query(
        "INSERT INTO posts (title, content, user_id, tags, metadata, is_published) VALUES (:title, :content, :user_id, :tags, :metadata, :is_published)",
        post_data.model_dump()
    )
    
    # Get created post
    post_id = result[0]["id"]
    posts = await db.execute_query("SELECT * FROM posts WHERE id = :id", {"id": post_id})
    
    return Post(**posts[0])

@app.get("/posts/", response_model=List[Post])
async def list_posts(skip: int = 0, limit: int = 10, db: MockPostgreSQLSystem = Depends(get_db)):
    """List posts with pagination"""
    posts = await db.execute_query(
        "SELECT * FROM posts ORDER BY created_at DESC LIMIT :limit OFFSET :skip",
        {"limit": limit, "skip": skip}
    )
    
    return [Post(**post) for post in posts]

@app.get("/posts/user/{user_id}", response_model=List[Post])
async def get_user_posts(user_id: int, db: MockPostgreSQLSystem = Depends(get_db)):
    """Get posts by user (uses index)"""
    posts = await db.execute_query(
        "SELECT * FROM posts WHERE user_id = :user_id ORDER BY created_at DESC",
        {"user_id": user_id}
    )
    
    return [Post(**post) for post in posts]

@app.get("/posts/search", response_model=List[Post])
async def search_posts(tags: List[str], db: MockPostgreSQLSystem = Depends(get_db)):
    """Search posts by tags (uses GIN index)"""
    posts = await db.execute_query(
        "SELECT * FROM posts WHERE tags @> :tags ORDER BY created_at DESC",
        {"tags": tags}
    )
    
    return [Post(**post) for post in posts]

# Query optimization endpoints
@app.post("/explain", response_model=QueryPlan)
async def explain_query(query: str, params: Dict[str, Any] = None, db: MockPostgreSQLSystem = Depends(get_db)):
    """Explain query execution plan"""
    explain_query = f"EXPLAIN ANALYZE {query}"
    results = await db.execute_query(explain_query, params)
    
    if not results:
        raise HTTPException(status_code=400, detail="Failed to explain query")
    
    return QueryPlan(**results[0])

@app.get("/indexes", response_model=List[IndexDefinition])
async def list_indexes(db: MockPostgreSQLSystem = Depends(get_db)):
    """List all database indexes"""
    return db.list_indexes()

@app.post("/indexes", response_model=IndexDefinition)
async def create_index(index_def: IndexDefinition, db: MockPostgreSQLSystem = Depends(get_db)):
    """Create new index"""
    success = await db.create_index(index_def)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to create index")
    
    return index_def

@app.delete("/indexes/{index_name}")
async def drop_index(index_name: str, db: MockPostgreSQLSystem = Depends(get_db)):
    """Drop index"""
    success = await db.drop_index(index_name)
    
    if not success:
        raise HTTPException(status_code=404, detail="Index not found")
    
    return {"message": f"Index {index_name} dropped successfully"}

@app.get("/pool-stats", response_model=ConnectionPoolStats)
async def get_pool_stats(db: MockPostgreSQLSystem = Depends(get_db)):
    """Get connection pool statistics"""
    return db.get_connection_pool_stats()

# Demo endpoints
@app.post("/demo/create-sample-data")
async def create_sample_data(db: MockPostgreSQLSystem = Depends(get_db)):
    """Create sample data for demonstration"""
    # Create sample users
    users = [
        UserCreate(username="alice", email="alice@example.com", full_name="Alice Johnson"),
        UserCreate(username="bob", email="bob@example.com", full_name="Bob Smith"),
        UserCreate(username="charlie", email="charlie@example.com", full_name="Charlie Brown")
    ]
    
    created_users = []
    for user_data in users:
        try:
            user = await create_user(user_data, db)
            created_users.append(user)
        except HTTPException:
            pass  # User might already exist
    
    # Create sample posts
    posts = [
        PostCreate(title="First Post", content="This is my first post", user_id=created_users[0].id, tags=["intro", "welcome"]),
        PostCreate(title="FastAPI Tips", content="Here are some FastAPI tips", user_id=created_users[0].id, tags=["fastapi", "tips"]),
        PostCreate(title="PostgreSQL Guide", content="Learn PostgreSQL", user_id=created_users[1].id, tags=["database", "postgresql"])
    ]
    
    created_posts = []
    for post_data in posts:
        try:
            post = await create_post(post_data, db)
            created_posts.append(post)
        except HTTPException:
            pass  # Post might already exist
    
    return {
        "message": "Sample data created",
        "users": len(created_users),
        "posts": len(created_posts),
        "user_ids": [user.id for user in created_users],
        "post_ids": [post.id for post in created_posts]
    }

@app.post("/demo/performance-test")
async def performance_test(db: MockPostgreSQLSystem = Depends(get_db)):
    """Run performance tests"""
    # Test index usage
    start_time = datetime.now()
    users = await db.execute_query("SELECT * FROM users WHERE email = 'alice@example.com'")
    indexed_time = (datetime.now() - start_time).total_seconds() * 1000
    
    # Test full table scan
    start_time = datetime.now()
    all_users = await db.execute_query("SELECT * FROM users")
    scan_time = (datetime.now() - start_time).total_seconds() * 1000
    
    # Get pool stats
    pool_stats = db.get_connection_pool_stats()
    
    return {
        "performance_tests": {
            "indexed_query_ms": indexed_time,
            "full_scan_query_ms": scan_time,
            "rows_returned": len(all_users)
        },
        "connection_pool": pool_stats.model_dump(),
        "indexes": len(db.list_indexes())
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "PostgreSQL Integration & Optimization",
        "features": [
            "Async PostgreSQL operations",
            "Connection pooling",
            "Query optimization with EXPLAIN",
            "Index management",
            "Performance monitoring"
        ],
        "endpoints": {
            "users": "/users/",
            "posts": "/posts/",
            "search": "/posts/search",
            "explain": "/explain",
            "indexes": "/indexes",
            "pool_stats": "/pool-stats",
            "demo": {
                "create_data": "/demo/create-sample-data",
                "performance_test": "/demo/performance-test"
            }
        },
        "postgresql_features": [
            "Connection pooling",
            "Index types (B-tree, GIN, etc.)",
            "Query planning with EXPLAIN ANALYZE",
            "JSONB support",
            "Full-text search"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
