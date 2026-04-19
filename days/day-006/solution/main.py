"""
Day 006 Solution - Task Management with Dependency Injection

Demonstrates:
- Generator dependencies (yield)
- Sub-dependencies
- Class-based dependencies
- Reusable DI patterns
"""

from fastapi import FastAPI, Depends, HTTPException, status, Query
from pydantic import BaseModel
from datetime import datetime
from typing import Annotated


# ============== Models ==============

class TaskBase(BaseModel):
    title: str
    description: str | None = None
    status: str = "pending"


class TaskCreate(TaskBase):
    pass


class TaskResponse(TaskBase):
    id: int
    created_at: datetime


class User(BaseModel):
    id: int
    username: str
    email: str


# ============== Dependencies ==============

class Settings:
    """Class-based dependency for app settings"""
    def __init__(self):
        self.app_name = "Task Manager Pro"
        self.version = "1.0.0"
        self.max_tasks_per_user = 100


def get_settings() -> Settings:
    """Get application settings"""
    return Settings()


async def get_db():
    """
    Database session dependency (generator)
    
    Simulates database connection lifecycle
    """
    print("[DB] Opening connection...")
    db = {"connection": "active", "data": {}}
    try:
        yield db
        print(f"[DB] Transaction committed")
    finally:
        print("[DB] Closing connection...")


async def get_current_user(
    token: Annotated[str, Query(description="Auth token")]
) -> User:
    """
    Get current user from auth token
    
    Simulates authentication
    """
    # Mock token validation
    valid_tokens = {
        "alice-token": User(id=1, username="alice", email="alice@example.com"),
        "bob-token": User(id=2, username="bob", email="bob@example.com")
    }
    
    if token not in valid_tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )
    
    return valid_tokens[token]


async def get_pagination(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10
) -> dict:
    """Reusable pagination dependency"""
    return {"skip": skip, "limit": limit}


async def get_task_collection(db: Annotated[dict, Depends(get_db)]):
    """
    Sub-dependency: Get task collection from DB
    
    Depends on get_db
    """
    if "tasks" not in db["data"]:
        db["data"]["tasks"] = []
    return db["data"]["tasks"]


# ============== Application Setup ==============

app = FastAPI(
    title="Task Manager Pro",
    description="Dependency injection example",
    version="0.1.0"
)

# Mock database
tasks_db: list[dict] = []
next_task_id: int = 1


# ============== Endpoints ==============

@app.get("/")
async def root(settings: Annotated[Settings, Depends(get_settings)]):
    """Root endpoint using class-based dependency"""
    return {
        "app": settings.app_name,
        "version": settings.version
    }


@app.get("/tasks/", response_model=list[TaskResponse])
async def list_tasks(
    pagination: Annotated[dict, Depends(get_pagination)],
    tasks: Annotated[list, Depends(get_task_collection)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """
    List tasks with pagination
    
    Uses:
    - get_pagination (reusable)
    - get_task_collection (sub-dependency)
    - get_current_user (auth)
    """
    skip = pagination["skip"]
    limit = pagination["limit"]
    
    return tasks[skip:skip + limit]


@app.post("/tasks/", response_model=TaskResponse, status_code=201)
async def create_task(
    task: TaskCreate,
    tasks: Annotated[list, Depends(get_task_collection)],
    current_user: Annotated[User, Depends(get_current_user)],
    settings: Annotated[Settings, Depends(get_settings)]
):
    """
    Create new task
    
    Validates:
    - User authenticated
    - Task limit per user
    """
    global next_task_id
    
    # Check task limit
    user_tasks = [t for t in tasks if t.get("owner_id") == current_user.id]
    if len(user_tasks) >= settings.max_tasks_per_user:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum {settings.max_tasks_per_user} tasks allowed"
        )
    
    task_data = task.model_dump()
    task_data["id"] = next_task_id
    task_data["created_at"] = datetime.now()
    task_data["owner_id"] = current_user.id
    
    tasks.append(task_data)
    next_task_id += 1
    
    return task_data


@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    tasks: Annotated[list, Depends(get_task_collection)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Get specific task"""
    for task in tasks:
        if task["id"] == task_id:
            return task
    
    raise HTTPException(
        status_code=404,
        detail=f"Task {task_id} not found"
    )


@app.get("/health")
async def health_check(db: Annotated[dict, Depends(get_db)]):
    """Health check using DB dependency"""
    return {
        "status": "healthy",
        "db_connection": db["connection"]
    }


# ============== Sample Data ==============

def seed_sample_data():
    """Seed sample tasks"""
    global tasks_db, next_task_id
    
    sample_tasks = [
        {"id": 1, "title": "Learn FastAPI", "description": "Complete the course", "status": "in_progress", "created_at": datetime.now(), "owner_id": 1},
        {"id": 2, "title": "Build project", "description": "Apply learnings", "status": "pending", "created_at": datetime.now(), "owner_id": 1}
    ]
    
    tasks_db.extend(sample_tasks)
    next_task_id = 3


if __name__ == "__main__":
    import uvicorn
    
    seed_sample_data()
    
    print("📋 Starting Task Manager Pro...")
    print("📖 Docs: http://localhost:8000/docs")
    print("\nTest tokens:")
    print("- alice-token")
    print("- bob-token")
    print("\nUsage: /tasks/?skip=0&limit=10&token=alice-token")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
