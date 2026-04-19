"""
Day 021 Solution: Background Tasks & Celery Integration
Demonstrates background task processing with Celery.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import asyncio
import uuid

app = FastAPI(
    title="Background Tasks & Celery Integration",
    description="FastAPI with background task processing",
    version="1.0.0"
)

# Enums
class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class TaskPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"

# Models
class TaskRequest(BaseModel):
    task_type: str
    data: dict = Field(default_factory=dict)
    priority: TaskPriority = TaskPriority.NORMAL
    delay_seconds: int = Field(default=0, ge=0)

class TaskResponse(BaseModel):
    task_id: str
    task_type: str
    status: TaskStatus
    priority: TaskPriority
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[dict] = None
    error: Optional[str] = None

class TaskCreate(BaseModel):
    name: str
    description: str
    task_type: str
    data: dict = Field(default_factory=dict)
    priority: TaskPriority = TaskPriority.NORMAL

# Mock Celery Task System
class MockCelerySystem:
    def __init__(self):
        self.tasks = {}
        self.task_queue = []
        self.running_tasks = {}
        self.next_task_id = 1
    
    def create_task(self, task_request: TaskRequest) -> str:
        """Create a new background task"""
        task_id = f"task_{self.next_task_id:06d}"
        self.next_task_id += 1
        
        task = {
            "task_id": task_id,
            "task_type": task_request.task_type,
            "status": TaskStatus.PENDING,
            "priority": task_request.priority,
            "created_at": datetime.now(),
            "started_at": None,
            "completed_at": None,
            "result": None,
            "error": None,
            "data": task_request.data,
            "delay_seconds": task_request.delay_seconds
        }
        
        self.tasks[task_id] = task
        
        # Add to queue based on priority
        self._add_to_queue(task)
        
        return task_id
    
    def _add_to_queue(self, task: dict):
        """Add task to queue based on priority"""
        priority_order = {
            TaskPriority.URGENT: 0,
            TaskPriority.HIGH: 1,
            TaskPriority.NORMAL: 2,
            TaskPriority.LOW: 3
        }
        
        task_priority = priority_order[task["priority"]]
        
        # Insert task in correct position
        inserted = False
        for i, queued_task in enumerate(self.task_queue):
            queued_priority = priority_order[queued_task["priority"]]
            if task_priority < queued_priority:
                self.task_queue.insert(i, task)
                inserted = True
                break
        
        if not inserted:
            self.task_queue.append(task)
    
    async def process_tasks(self):
        """Process tasks from queue"""
        while self.task_queue:
            task = self.task_queue.pop(0)
            
            # Check for delay
            if task["delay_seconds"] > 0:
                await asyncio.sleep(task["delay_seconds"])
            
            # Update task status
            task["status"] = TaskStatus.RUNNING
            task["started_at"] = datetime.now()
            self.running_tasks[task["task_id"]] = task
            
            try:
                # Process task based on type
                result = await self._execute_task(task)
                
                # Update task with result
                task["status"] = TaskStatus.COMPLETED
                task["completed_at"] = datetime.now()
                task["result"] = result
                
            except Exception as e:
                # Update task with error
                task["status"] = TaskStatus.FAILED
                task["completed_at"] = datetime.now()
                task["error"] = str(e)
            
            # Remove from running tasks
            self.running_tasks.pop(task["task_id"], None)
    
    async def _execute_task(self, task: dict) -> dict:
        """Execute specific task based on type"""
        task_type = task["task_type"]
        data = task["data"]
        
        if task_type == "send_email":
            # Simulate sending email
            await asyncio.sleep(2)
            return {
                "message": f"Email sent to {data.get('to', 'unknown')}",
                "subject": data.get("subject", "No subject"),
                "sent_at": datetime.now()
            }
        
        elif task_type == "generate_report":
            # Simulate report generation
            await asyncio.sleep(5)
            return {
                "report_type": data.get("report_type", "general"),
                "records_processed": 1000,
                "generated_at": datetime.now(),
                "file_path": f"/reports/report_{task['task_id']}.pdf"
            }
        
        elif task_type == "process_data":
            # Simulate data processing
            await asyncio.sleep(3)
            return {
                "records_processed": data.get("record_count", 100),
                "processing_time": "3.2 seconds",
                "processed_at": datetime.now()
            }
        
        elif task_type == "cleanup_files":
            # Simulate file cleanup
            await asyncio.sleep(1)
            return {
                "files_deleted": data.get("file_count", 10),
                "space_freed": "250 MB",
                "cleaned_at": datetime.now()
            }
        
        else:
            raise ValueError(f"Unknown task type: {task_type}")
    
    def get_task_status(self, task_id: str) -> Optional[dict]:
        """Get task status"""
        return self.tasks.get(task_id)
    
    def get_all_tasks(self) -> List[dict]:
        """Get all tasks"""
        return list(self.tasks.values())
    
    def get_tasks_by_status(self, status: TaskStatus) -> List[dict]:
        """Get tasks by status"""
        return [task for task in self.tasks.values() if task["status"] == status]
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a task"""
        task = self.tasks.get(task_id)
        if not task:
            return False
        
        if task["status"] == TaskStatus.PENDING:
            # Remove from queue
            if task in self.task_queue:
                self.task_queue.remove(task)
            
            task["status"] = TaskStatus.FAILED
            task["completed_at"] = datetime.now()
            task["error"] = "Task cancelled by user"
            return True
        
        elif task["status"] == TaskStatus.RUNNING:
            # Cannot cancel running tasks in this mock implementation
            return False
        
        return False
    
    def retry_task(self, task_id: str) -> bool:
        """Retry a failed task"""
        task = self.tasks.get(task_id)
        if not task:
            return False
        
        if task["status"] == TaskStatus.FAILED:
            # Reset task and add to queue
            task["status"] = TaskStatus.PENDING
            task["started_at"] = None
            task["completed_at"] = None
            task["result"] = None
            task["error"] = None
            
            self._add_to_queue(task)
            return True
        
        return False

# Initialize mock Celery system
celery_system = MockCelerySystem()

# Background task processor
async def background_task_processor():
    """Background task processor"""
    while True:
        await celery_system.process_tasks()
        await asyncio.sleep(1)  # Check for new tasks every second

# Start background processor
@app.on_event("startup")
async def startup_event():
    """Start background task processor"""
    asyncio.create_task(background_task_processor())

# API Endpoints
@app.post("/tasks/", response_model=TaskResponse, status_code=201)
async def create_task(task_request: TaskRequest):
    """Create a new background task"""
    task_id = celery_system.create_task(task_request)
    task = celery_system.get_task_status(task_id)
    
    return TaskResponse(**task)

@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str):
    """Get task status"""
    task = celery_system.get_task_status(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return TaskResponse(**task)

@app.get("/tasks/", response_model=List[TaskResponse])
async def list_tasks(status: Optional[TaskStatus] = None):
    """List all tasks or filter by status"""
    if status:
        tasks = celery_system.get_tasks_by_status(status)
    else:
        tasks = celery_system.get_all_tasks()
    
    return [TaskResponse(**task) for task in tasks]

@app.post("/tasks/{task_id}/cancel")
async def cancel_task(task_id: str):
    """Cancel a pending task"""
    success = celery_system.cancel_task(task_id)
    
    if not success:
        task = celery_system.get_task_status(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        else:
            raise HTTPException(status_code=400, detail="Task cannot be cancelled (already running or completed)")
    
    return {"message": f"Task {task_id} cancelled successfully"}

@app.post("/tasks/{task_id}/retry")
async def retry_task(task_id: str):
    """Retry a failed task"""
    success = celery_system.retry_task(task_id)
    
    if not success:
        task = celery_system.get_task_status(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        else:
            raise HTTPException(status_code=400, detail="Task cannot be retried (not failed)")
    
    return {"message": f"Task {task_id} queued for retry"}

@app.get("/tasks/stats")
async def get_task_stats():
    """Get task statistics"""
    all_tasks = celery_system.get_all_tasks()
    
    stats = {
        "total_tasks": len(all_tasks),
        "pending": len(celery_system.get_tasks_by_status(TaskStatus.PENDING)),
        "running": len(celery_system.get_tasks_by_status(TaskStatus.RUNNING)),
        "completed": len(celery_system.get_tasks_by_status(TaskStatus.COMPLETED)),
        "failed": len(celery_system.get_tasks_by_status(TaskStatus.FAILED)),
        "queue_length": len(celery_system.task_queue)
    }
    
    return stats

# Demo endpoints
@app.post("/demo/send-email")
async def demo_send_email(to: str, subject: str, message: str):
    """Demo: Send email task"""
    task_request = TaskRequest(
        task_type="send_email",
        data={"to": to, "subject": subject, "message": message},
        priority=TaskPriority.NORMAL
    )
    
    task_id = celery_system.create_task(task_request)
    task = celery_system.get_task_status(task_id)
    
    return {
        "message": "Email task created",
        "task_id": task_id,
        "task": TaskResponse(**task)
    }

@app.post("/demo/generate-report")
async def demo_generate_report(report_type: str, user_id: str):
    """Demo: Generate report task"""
    task_request = TaskRequest(
        task_type="generate_report",
        data={"report_type": report_type, "user_id": user_id},
        priority=TaskPriority.HIGH
    )
    
    task_id = celery_system.create_task(task_request)
    task = celery_system.get_task_status(task_id)
    
    return {
        "message": "Report generation task created",
        "task_id": task_id,
        "task": TaskResponse(**task)
    }

@app.post("/demo/process-data")
async def demo_process_data(record_count: int = 100):
    """Demo: Process data task"""
    task_request = TaskRequest(
        task_type="process_data",
        data={"record_count": record_count},
        priority=TaskPriority.NORMAL,
        delay_seconds=2  # Start after 2 seconds
    )
    
    task_id = celery_system.create_task(task_request)
    task = celery_system.get_task_status(task_id)
    
    return {
        "message": "Data processing task created",
        "task_id": task_id,
        "task": TaskResponse(**task)
    }

@app.post("/demo/cleanup-files")
async def demo_cleanup_files(file_count: int = 10):
    """Demo: Cleanup files task"""
    task_request = TaskRequest(
        task_type="cleanup_files",
        data={"file_count": file_count},
        priority=TaskPriority.LOW
    )
    
    task_id = celery_system.create_task(task_request)
    task = celery_system.get_task_status(task_id)
    
    return {
        "message": "File cleanup task created",
        "task_id": task_id,
        "task": TaskResponse(**task)
    }

@app.post("/demo/create-multiple-tasks")
async def demo_create_multiple_tasks():
    """Create multiple tasks to demonstrate queue processing"""
    tasks_created = []
    
    # Create multiple tasks with different priorities
    task_configs = [
        {"type": "send_email", "priority": TaskPriority.LOW, "delay": 0},
        {"type": "generate_report", "priority": TaskPriority.URGENT, "delay": 0},
        {"type": "process_data", "priority": TaskPriority.NORMAL, "delay": 1},
        {"type": "cleanup_files", "priority": TaskPriority.HIGH, "delay": 0},
        {"type": "send_email", "priority": TaskPriority.NORMAL, "delay": 2},
    ]
    
    for i, config in enumerate(task_configs):
        task_request = TaskRequest(
            task_type=config["type"],
            data={"batch_id": i, "data": f"sample_data_{i}"},
            priority=config["priority"],
            delay_seconds=config["delay"]
        )
        
        task_id = celery_system.create_task(task_request)
        tasks_created.append(task_id)
    
    return {
        "message": f"Created {len(tasks_created)} tasks",
        "task_ids": tasks_created,
        "queue_length": len(celery_system.task_queue)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Background Tasks & Celery Integration",
        "features": [
            "Asynchronous task processing",
            "Priority-based queuing",
            "Task status tracking",
            "Task cancellation and retry",
            "Delayed task execution"
        ],
        "endpoints": {
            "create_task": "/tasks/",
            "get_task": "/tasks/{task_id}",
            "list_tasks": "/tasks/",
            "cancel_task": "/tasks/{task_id}/cancel",
            "retry_task": "/tasks/{task_id}/retry",
            "task_stats": "/tasks/stats"
        },
        "demo_endpoints": {
            "send_email": "/demo/send-email",
            "generate_report": "/demo/generate-report",
            "process_data": "/demo/process-data",
            "cleanup_files": "/demo/cleanup-files",
            "multiple_tasks": "/demo/create-multiple-tasks"
        },
        "task_types": [
            "send_email",
            "generate_report", 
            "process_data",
            "cleanup_files"
        ],
        "priorities": [p.value for p in TaskPriority]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
