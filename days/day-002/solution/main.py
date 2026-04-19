"""
Day 002 Solution - Complete Routing Implementation

Task Management API with:
- All HTTP methods
- Route ordering
- Advanced filtering
- Nested routes
- Proper validation
"""

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Annotated


# ============== Models ==============

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str | None = Field(None, max_length=1000)
    status: str = Field(default="pending")
    priority: int = Field(default=3, ge=1, le=5)


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = None
    status: str | None = None
    priority: int | None = Field(None, ge=1, le=5)


class TaskResponse(TaskBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None


class SubtaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    completed: bool = False


class SubtaskCreate(SubtaskBase):
    pass


class SubtaskResponse(SubtaskBase):
    id: int
    task_id: int
    created_at: datetime


# ============== Application Setup ==============

app = FastAPI(
    title="Task Management API",
    description="Complete routing demonstration",
    version="0.1.0"
)

# Mock databases
tasks_db: list[dict] = []
subtasks_db: list[dict] = []
next_task_id: int = 1
next_subtask_id: int = 1


# ============== Root & Health Endpoints ==============

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Task Management API", "version": "0.1.0"}


@app.get("/tasks/stats")
async def get_task_stats():
    """Get task statistics"""
    total = len(tasks_db)
    if total == 0:
        return {
            "total": 0,
            "by_status": {},
            "average_priority": 0
        }
    
    by_status = {}
    for task in tasks_db:
        status = task["status"]
        by_status[status] = by_status.get(status, 0) + 1
    
    avg_priority = sum(task["priority"] for task in tasks_db) / total
    
    return {
        "total": total,
        "by_status": by_status,
        "average_priority": round(avg_priority, 2)
    }


# ============== Main Task Endpoints ==============

@app.post("/tasks/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate):
    """Create a new task"""
    global next_task_id
    
    now = datetime.now()
    task_data = task.model_dump()
    task_data["id"] = next_task_id
    task_data["created_at"] = now
    task_data["updated_at"] = None
    
    tasks_db.append(task_data)
    next_task_id += 1
    
    return task_data


@app.get("/tasks/")
async def list_tasks(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    status_filter: Annotated[str | None, Query(alias="status")] = None,
    min_priority: Annotated[int | None, Query(ge=1, le=5)] = None
):
    """List all tasks with filtering and pagination"""
    filtered = tasks_db.copy()
    
    if status_filter:
        filtered = [t for t in filtered if t["status"] == status_filter]
    
    if min_priority:
        filtered = [t for t in filtered if t["priority"] >= min_priority]
    
    total = len(filtered)
    paginated = filtered[skip:skip + limit]
    
    return {
        "items": paginated,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int):
    """Get specific task"""
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task {task_id} not found"
    )


@app.patch("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task_update: TaskUpdate):
    """Partially update a task"""
    for task in tasks_db:
        if task["id"] == task_id:
            update_data = task_update.model_dump(exclude_unset=True)
            task.update(update_data)
            task["updated_at"] = datetime.now()
            return task
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task {task_id} not found"
    )


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int):
    """Delete a task"""
    for i, task in enumerate(tasks_db):
        if task["id"] == task_id:
            del tasks_db[i]
            # Also delete subtasks
            global subtasks_db
            subtasks_db = [st for st in subtasks_db if st["task_id"] != task_id]
            return None
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task {task_id} not found"
    )


# ============== Bulk Operations (Advanced Challenge) ==============

@app.patch("/tasks/bulk/status")
async def bulk_update_status(
    task_ids: list[int],
    new_status: str
):
    """Update status for multiple tasks at once"""
    valid_statuses = ["pending", "in_progress", "completed"]
    if new_status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Must be one of: {valid_statuses}"
        )
    
    updated = []
    for task in tasks_db:
        if task["id"] in task_ids:
            task["status"] = new_status
            task["updated_at"] = datetime.now()
            updated.append(task["id"])
    
    return {
        "updated_count": len(updated),
        "updated_ids": updated
    }


# ============== Subtask Endpoints (Nested Routes) ==============

@app.post("/tasks/{task_id}/subtasks/", response_model=SubtaskResponse, status_code=201)
async def create_subtask(task_id: int, subtask: SubtaskCreate):
    """Add a subtask to a task"""
    global next_subtask_id
    
    # Verify task exists
    task_exists = any(t["id"] == task_id for t in tasks_db)
    if not task_exists:
        raise HTTPException(
            status_code=404,
            detail=f"Task {task_id} not found"
        )
    
    subtask_data = subtask.model_dump()
    subtask_data["id"] = next_subtask_id
    subtask_data["task_id"] = task_id
    subtask_data["created_at"] = datetime.now()
    
    subtasks_db.append(subtask_data)
    next_subtask_id += 1
    
    return subtask_data


@app.get("/tasks/{task_id}/subtasks/")
async def list_subtasks(task_id: int):
    """List all subtasks for a task"""
    task_subtasks = [st for st in subtasks_db if st["task_id"] == task_id]
    return {
        "task_id": task_id,
        "subtasks": task_subtasks,
        "count": len(task_subtasks)
    }


@app.get("/tasks/{task_id}/subtasks/{subtask_id}", response_model=SubtaskResponse)
async def get_subtask(task_id: int, subtask_id: int):
    """Get specific subtask"""
    for subtask in subtasks_db:
        if subtask["id"] == subtask_id and subtask["task_id"] == task_id:
            return subtask
    
    raise HTTPException(
        status_code=404,
        detail=f"Subtask {subtask_id} not found for task {task_id}"
    )


# ============== Sample Data ==============

def seed_sample_data():
    """Seed sample tasks for testing"""
    global tasks_db, next_task_id
    
    sample_tasks = [
        {
            "id": 1,
            "title": "Complete FastAPI course",
            "description": "Finish all 100 days",
            "status": "in_progress",
            "priority": 5,
            "created_at": datetime.now(),
            "updated_at": None
        },
        {
            "id": 2,
            "title": "Build portfolio project",
            "description": "Create a full-stack app",
            "status": "pending",
            "priority": 4,
            "created_at": datetime.now(),
            "updated_at": None
        },
        {
            "id": 3,
            "title": "Learn async programming",
            "description": "Master async/await",
            "status": "completed",
            "priority": 3,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
    ]
    
    tasks_db.extend(sample_tasks)
    next_task_id = 4


if __name__ == "__main__":
    import uvicorn
    
    seed_sample_data()
    
    print("🚀 Starting Task Management API...")
    print("📖 Docs: http://localhost:8000/docs")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
