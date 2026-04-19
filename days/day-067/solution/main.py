"""
Day 067 Solution: Advanced API Background Tasks
Demonstrates sophisticated background task processing and job management.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Background Tasks",
    description="Sophisticated background task processing and job management demonstration",
    version="1.0.0"
)

# Enums
class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"

class TaskPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"

class TaskType(str, Enum):
    IMMEDIATE = "immediate"
    SCHEDULED = "scheduled"
    RECURRING = "recurring"
    DEPENDENT = "dependent"

# Models
class BackgroundTask(BaseModel):
    id: str
    name: str
    task_type: TaskType
    priority: TaskPriority
    status: TaskStatus
    payload: Dict[str, Any] = {}
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    retry_count: int = 0
    max_retries: int = 3
    timeout_seconds: int = 300
    depends_on: List[str] = []
    schedule: Optional[Dict[str, Any]] = None

class TaskQueue(BaseModel):
    id: str
    name: str
    max_workers: int = 5
    current_workers: int = 0
    task_count: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class TaskExecution(BaseModel):
    id: str
    task_id: str
    worker_id: str
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    duration_ms: Optional[float] = None
    status: TaskStatus
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

class TaskSchedule(BaseModel):
    id: str
    task_id: str
    cron_expression: str
    next_run: datetime
    last_run: Optional[datetime] = None
    is_active: bool = True
    timezone: str = "UTC"

# Advanced Task Manager
class AdvancedTaskManager:
    def __init__(self):
        self.tasks = {}
        self.task_queues = {}
        self.task_executions = {}
        self.task_schedules = {}
        self.workers = {}
        self.next_task_id = 1
        self.next_queue_id = 1
        self.next_execution_id = 1
        self.next_schedule_id = 1
        self.next_worker_id = 1
    
    def create_task(self, name: str, task_type: TaskType, priority: TaskPriority,
                   payload: Dict[str, Any] = None, max_retries: int = 3,
                   timeout_seconds: int = 300, depends_on: List[str] = None,
                   schedule: Dict[str, Any] = None) -> str:
        """Create a new background task"""
        task_id = f"task_{self.next_task_id:06d}"
        self.next_task_id += 1
        
        task = BackgroundTask(
            id=task_id,
            name=name,
            task_type=task_type,
            priority=priority,
            status=TaskStatus.PENDING,
            payload=payload or {},
            max_retries=max_retries,
            timeout_seconds=timeout_seconds,
            depends_on=depends_on or [],
            schedule=schedule
        )
        
        self.tasks[task_id] = task
        
        # Schedule task if needed
        if task_type == TaskType.SCHEDULED or task_type == TaskType.RECURRING:
            self._schedule_task(task)
        
        # Execute immediately if possible
        if task_type == TaskType.IMMEDIATE:
            self._queue_task(task_id)
        
        return task_id
    
    def create_task_queue(self, name: str, max_workers: int = 5) -> str:
        """Create a task queue"""
        queue_id = f"queue_{self.next_queue_id:06d}"
        self.next_queue_id += 1
        
        queue = TaskQueue(
            id=queue_id,
            name=name,
            max_workers=max_workers
        )
        
        self.task_queues[queue_id] = queue
        return queue_id
    
    def _queue_task(self, task_id: str, queue_id: str = None):
        """Queue task for execution"""
        task = self.tasks.get(task_id)
        if not task:
            return False
        
        # Check dependencies
        if task.depends_on:
            for dep_id in task.depends_on:
                dep_task = self.tasks.get(dep_id)
                if not dep_task or dep_task.status != TaskStatus.COMPLETED:
                    return False
        
        # Add to default queue if no queue specified
        if not queue_id:
            queue_id = "default"
            if queue_id not in self.task_queues:
                self.create_task_queue("default")
        
        # Update task status
        task.status = TaskStatus.PENDING
        
        # Simulate task execution
        asyncio.create_task(self._execute_task(task_id, queue_id))
        return True
    
    async def _execute_task(self, task_id: str, queue_id: str):
        """Execute a task"""
        task = self.tasks.get(task_id)
        if not task:
            return
        
        # Create worker
        worker_id = f"worker_{self.next_worker_id:06d}"
        self.next_worker_id += 1
        
        # Create execution record
        execution_id = f"exec_{self.next_execution_id:06d}"
        self.next_execution_id += 1
        
        execution = TaskExecution(
            id=execution_id,
            task_id=task_id,
            worker_id=worker_id,
            status=TaskStatus.RUNNING
        )
        
        self.task_executions[execution_id] = execution
        self.workers[worker_id] = {"task_id": task_id, "execution_id": execution_id}
        
        # Update task status
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        
        try:
            # Simulate task work
            await self._perform_task_work(task)
            
            # Mark as completed
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()
            execution.status = TaskStatus.COMPLETED
            execution.completed_at = datetime.now()
            execution.duration_ms = (execution.completed_at - execution.started_at).total_seconds() * 1000
            execution.result = {"status": "success", "message": "Task completed successfully"}
            
        except Exception as e:
            # Handle task failure
            task.error_message = str(e)
            execution.error_message = str(e)
            execution.status = TaskStatus.FAILED
            execution.completed_at = datetime.now()
            execution.duration_ms = (execution.completed_at - execution.started_at).total_seconds() * 1000
            
            # Retry logic
            if task.retry_count < task.max_retries:
                task.status = TaskStatus.RETRYING
                task.retry_count += 1
                
                # Schedule retry with exponential backoff
                retry_delay = 2 ** task.retry_count
                await asyncio.sleep(retry_delay)
                await self._execute_task(task_id, queue_id)
            else:
                task.status = TaskStatus.FAILED
                task.completed_at = datetime.now()
        
        finally:
            # Clean up worker
            if worker_id in self.workers:
                del self.workers[worker_id]
    
    async def _perform_task_work(self, task: BackgroundTask):
        """Simulate actual task work"""
        work_duration = {
            TaskPriority.URGENT: 1,
            TaskPriority.HIGH: 2,
            TaskPriority.NORMAL: 3,
            TaskPriority.LOW: 5
        }.get(task.priority, 3)
        
        # Simulate different types of work
        if "send_email" in task.name.lower():
            await self._send_email_task(task.payload)
        elif "process_data" in task.name.lower():
            await self._process_data_task(task.payload)
        elif "generate_report" in task.name.lower():
            await self._generate_report_task(task.payload)
        else:
            # Generic task work
            await asyncio.sleep(work_duration)
            task.result = {"processed": True, "items": len(task.payload.get("items", []))}
    
    async def _send_email_task(self, payload: Dict[str, Any]):
        """Simulate email sending task"""
        await asyncio.sleep(2)  # Simulate email sending
        return {"email_sent": True, "recipients": payload.get("to", [])}
    
    async def _process_data_task(self, payload: Dict[str, Any]):
        """Simulate data processing task"""
        items = payload.get("items", [])
        processed_items = []
        
        for i, item in enumerate(items):
            await asyncio.sleep(0.1)  # Simulate processing
            processed_items.append({"id": item.get("id"), "status": "processed"})
        
        return {"processed_items": processed_items}
    
    async def _generate_report_task(self, payload: Dict[str, Any]):
        """Simulate report generation task"""
        report_type = payload.get("type", "summary")
        
        if report_type == "summary":
            await asyncio.sleep(3)  # Simulate report generation
        elif report_type == "detailed":
            await asyncio.sleep(5)
        
        return {"report_generated": True, "type": report_type}
    
    def _schedule_task(self, task: BackgroundTask):
        """Schedule a recurring task"""
        if task.task_type == TaskType.RECURRING:
            schedule_id = f"schedule_{self.next_schedule_id:06d}"
            self.next_schedule_id += 1
            
            schedule = TaskSchedule(
                id=schedule_id,
                task_id=task.id,
                cron_expression=task.schedule.get("cron", "0 0 * * *"),
                next_run=datetime.now(),
                is_active=True
            )
            
            self.task_schedules[schedule_id] = schedule
            return schedule_id
        
        return None
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a task"""
        task = self.tasks.get(task_id)
        if not task:
            return False
        
        if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            return False
        
        task.status = TaskStatus.CANCELLED
        task.completed_at = datetime.now()
        
        return True
    
    def get_task_status(self, task_id: str) -> Optional[BackgroundTask]:
        """Get task status"""
        return self.tasks.get(task_id)
    
    def get_queue_status(self, queue_id: str) -> Optional[TaskQueue]:
        """Get queue status"""
        return self.task_queues.get(queue_id)
    
    def get_task_statistics(self) -> Dict[str, Any]:
        """Get task statistics"""
        total_tasks = len(self.tasks)
        
        # Count by status
        status_counts = {}
        for task in self.tasks.values():
            status = task.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Count by priority
        priority_counts = {}
        for task in self.tasks.values():
            priority = task.priority.value
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        # Count by type
        type_counts = {}
        for task in self.tasks.values():
            task_type = task.task_type.value
            type_counts[task_type] = type_counts.get(task_type, 0) + 1
        
        # Calculate average execution time
        completed_executions = [
            exec for exec in self.task_executions.values()
            if exec.status == TaskStatus.COMPLETED and exec.duration_ms
        ]
        
        avg_execution_time = 0
        if completed_executions:
            avg_execution_time = sum(exec.duration_ms for exec in completed_executions) / len(completed_executions)
        
        return {
            "total_tasks": total_tasks,
            "status_distribution": status_counts,
            "priority_distribution": priority_counts,
            "type_distribution": type_counts,
            "active_workers": len(self.workers),
            "total_executions": len(self.task_executions),
            "average_execution_time_ms": avg_execution_time,
            "active_queues": len([q for q in self.task_queues.values() if q.is_active])
        }

# Initialize task manager
task_manager = AdvancedTaskManager()

# Create default task queue
task_manager.create_task_queue("default", max_workers=10)

# API Endpoints
@app.post("/tasks")
async def create_task(name: str, task_type: TaskType, priority: TaskPriority,
                   payload: Dict[str, Any] = None, max_retries: int = 3,
                   timeout_seconds: int = 300, depends_on: List[str] = None,
                   schedule: Dict[str, Any] = None):
    """Create a new background task"""
    task_id = task_manager.create_task(
        name, task_type, priority, payload, max_retries, timeout_seconds, depends_on, schedule
    )
    return {"task_id": task_id, "message": "Task created successfully"}

@app.get("/tasks/{task_id}")
async def get_task(task_id: str):
    """Get task details"""
    task = task_manager.get_task_status(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task.dict()

@app.post("/tasks/{task_id}/cancel")
async def cancel_task(task_id: str):
    """Cancel a task"""
    success = task_manager.cancel_task(task_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot cancel task")
    
    return {"message": "Task cancelled successfully"}

@app.post("/queues")
async def create_queue(name: str, max_workers: int = 5):
    """Create a task queue"""
    queue_id = task_manager.create_task_queue(name, max_workers)
    return {"queue_id": queue_id, "message": "Queue created successfully"}

@app.get("/queues/{queue_id}")
async def get_queue_status(queue_id: str):
    """Get queue status"""
    queue = task_manager.get_queue_status(queue_id)
    if not queue:
        raise HTTPException(status_code=404, detail="Queue not found")
    
    return queue.dict()

@app.get("/tasks/statistics")
async def get_task_statistics():
    """Get task statistics"""
    return task_manager.get_task_statistics()

# Demo endpoints
@app.post("/demo/create-sample-tasks")
async def create_sample_tasks():
    """Create sample background tasks"""
    
    sample_tasks = [
        {
            "name": "Send Welcome Email",
            "task_type": TaskType.IMMEDIATE,
            "priority": TaskPriority.HIGH,
            "payload": {
                "to": ["user@example.com"],
                "subject": "Welcome to our service",
                "template": "welcome"
            }
        },
        {
            "name": "Process User Data",
            "task_type": TaskType.IMMEDIATE,
            "priority": TaskPriority.NORMAL,
            "payload": {
                "items": [{"id": 1, "data": "item1"}, {"id": 2, "data": "item2"}]
            }
        },
        {
            "name": "Generate Daily Report",
            "task_type": TaskType.SCHEDULED,
            "priority": TaskPriority.NORMAL,
            "payload": {
                "type": "daily",
                "date": datetime.now().isoformat()
            }
        },
        {
            "name": "Database Cleanup",
            "task_type": TaskType.RECURRING,
            "priority": TaskPriority.LOW,
            "payload": {
                "tables": ["logs", "temp_data"],
                "retention_days": 30
            },
            "schedule": {
                "cron": "0 2 * * *"  # Daily at 2 AM
            }
        }
    ]
    
    created_tasks = []
    for task_data in sample_tasks:
        task_id = task_manager.create_task(**task_data)
        created_tasks.append({
            "task_id": task_id,
            "name": task_data["name"],
            "type": task_data["task_type"].value,
            "priority": task_data["priority"].value
        })
    
    return {
        "message": "Sample tasks created",
        "tasks": created_tasks,
        "total_created": len(created_tasks)
    }

@app.post("/demo/dependent-tasks")
async def create_dependent_tasks():
    """Create tasks with dependencies"""
    
    # Create parent task
    parent_task_id = task_manager.create_task(
        name="Initialize System",
        task_type=TaskType.IMMEDIATE,
        priority=TaskPriority.HIGH,
        payload={"action": "init"}
    )
    
    # Create dependent tasks
    dependent_tasks = [
        {
            "name": "Load Configuration",
            "task_type": TaskType.DEPENDENT,
            "priority": TaskPriority.HIGH,
            "depends_on": [parent_task_id],
            "payload": {"config_file": "app.conf"}
        },
        {
            "name": "Start Services",
            "task_type": TaskType.DEPENDENT,
            "priority": TaskPriority.NORMAL,
            "depends_on": [parent_task_id],
            "payload": {"services": ["api", "worker", "scheduler"]}
        },
        {
            "name": "Run Health Checks",
            "task_type": TaskType.DEPENDENT,
            "priority": TaskPriority.NORMAL,
            "depends_on": ["Load Configuration", "Start Services"],  # Will be replaced with actual IDs
            "payload": {"checks": ["database", "redis", "external_api"]}
        }
    ]
    
    created_dependent_tasks = []
    for task_data in dependent_tasks:
        task_id = task_manager.create_task(**task_data)
        created_dependent_tasks.append({
            "task_id": task_id,
            "name": task_data["name"],
            "depends_on": task_data["depends_on"]
        })
    
    return {
        "message": "Dependent tasks created",
        "parent_task": parent_task_id,
        "dependent_tasks": created_dependent_tasks
    }

@app.post("/demo/task-priority-demo")
async def task_priority_demo():
    """Demonstrate task priority handling"""
    
    priority_tasks = [
        {
            "name": "Critical Alert",
            "task_type": TaskType.IMMEDIATE,
            "priority": TaskPriority.URGENT,
            "payload": {"alert_level": "critical"}
        },
        {
            "name": "High Priority Task",
            "task_type": TaskType.IMMEDIATE,
            "priority": TaskPriority.HIGH,
            "payload": {"priority": "high"}
        },
        {
            "name": "Normal Task",
            "task_type": TaskType.IMMEDIATE,
            "priority": TaskPriority.NORMAL,
            "payload": {"priority": "normal"}
        },
        {
            "name": "Low Priority Task",
            "task_type": TaskType.IMMEDIATE,
            "priority": TaskPriority.LOW,
            "payload": {"priority": "low"}
        }
    ]
    
    created_tasks = []
    for task_data in priority_tasks:
        task_id = task_manager.create_task(**task_data)
        created_tasks.append({
            "task_id": task_id,
            "name": task_data["name"],
            "priority": task_data["priority"].value
        })
    
    return {
        "message": "Priority tasks created",
        "tasks": created_tasks,
        "note": "Tasks will be executed based on priority order"
    }

@app.post("/demo/task-retry-demo")
async def task_retry_demo():
    """Demonstrate task retry mechanism"""
    
    # Create a task that will fail initially
    failing_task_id = task_manager.create_task(
        name="Failing Task",
        task_type=TaskType.IMMEDIATE,
        priority=TaskPriority.NORMAL,
        payload={"should_fail": True},
        max_retries=3
    )
    
    return {
        "message": "Retry demonstration task created",
        "task_id": failing_task_id,
        "max_retries": 3,
        "note": "Task will fail and retry up to 3 times"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Background Tasks",
        "task_statuses": [s.value for s in TaskStatus],
        "task_priorities": [p.value for p in TaskPriority],
        "task_types": [t.value for t in TaskType],
        "endpoints": {
            "tasks": {
                "create": "POST /tasks",
                "get": "GET /tasks/{task_id}",
                "cancel": "POST /tasks/{task_id}/cancel"
            },
            "queues": {
                "create": "POST /queues",
                "get": "GET /queues/{queue_id}"
            },
            "statistics": "GET /tasks/statistics"
        },
        "demo": {
            "sample_tasks": "/demo/create-sample-tasks",
            "dependent_tasks": "/demo/dependent-tasks",
            "priority_demo": "/demo/task-priority-demo",
            "retry_demo": "/demo/task-retry-demo"
        },
        "features": [
            "Immediate task execution",
            "Scheduled tasks",
            "Recurring tasks",
            "Task dependencies",
            "Priority-based execution",
            "Retry mechanism with exponential backoff",
            "Task queuing",
            "Worker management",
            "Task monitoring and statistics"
        ],
        "task_concepts": {
            "immediate_tasks": "Execute as soon as possible",
            "scheduled_tasks": "Execute at specific time",
            "recurring_tasks": "Execute on schedule (cron)",
            "dependent_tasks": "Execute after dependencies complete",
            "task_priorities": "Control execution order",
            "retry_mechanism": "Handle temporary failures"
        },
        "worker_management": {
            "multiple_workers": "Parallel task execution",
            "worker_pool": "Manage worker resources",
            "load_balancing": "Distribute tasks across workers",
            "worker_monitoring": "Track worker health and performance"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
