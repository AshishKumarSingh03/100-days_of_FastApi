"""
Day 048 Solution: Advanced Background Tasks
Demonstrates advanced background task processing and job scheduling.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import uuid

app = FastAPI(
    title="Advanced Background Tasks",
    description="Advanced background task processing and job scheduling demonstration",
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
    CRITICAL = "critical"

class ScheduleType(str, Enum):
    ONCE = "once"
    RECURRING = "recurring"
    CRON = "cron"

# Models
class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    task_type: str
    priority: TaskPriority = TaskPriority.NORMAL
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    timeout_seconds: int = 300
    dependencies: List[str] = []

class ScheduledTask(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    task_type: str
    schedule_type: ScheduleType
    schedule_config: Dict[str, Any]
    is_active: bool = True
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    run_count: int = 0
    created_at: datetime = Field(default_factory=datetime.now)

class TaskExecution(BaseModel):
    task_id: str
    execution_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    status: TaskStatus = TaskStatus.RUNNING
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    logs: List[str] = []

# Task Queue
class TaskQueue:
    def __init__(self):
        self.tasks = {}
        self.task_queue = []
        self.running_tasks = {}
        self.completed_tasks = {}
        self.task_executions = {}
        self.workers = {}
        self.max_workers = 5
        self.next_task_id = 1
    
    def add_task(self, name: str, task_type: str, priority: TaskPriority = TaskPriority.NORMAL,
                 max_retries: int = 3, timeout_seconds: int = 300, 
                 dependencies: List[str] = None, **kwargs) -> str:
        """Add task to queue"""
        task_id = f"task_{self.next_task_id:06d}"
        self.next_task_id += 1
        
        task = Task(
            id=task_id,
            name=name,
            task_type=task_type,
            priority=priority,
            max_retries=max_retries,
            timeout_seconds=timeout_seconds,
            dependencies=dependencies or [],
            **kwargs
        )
        
        self.tasks[task_id] = task
        
        # Add to priority queue
        self._add_to_queue(task)
        
        # Try to execute if workers available
        self._process_queue()
        
        return task_id
    
    def _add_to_queue(self, task: Task):
        """Add task to priority queue"""
        priority_order = {
            TaskPriority.CRITICAL: 0,
            TaskPriority.HIGH: 1,
            TaskPriority.NORMAL: 2,
            TaskPriority.LOW: 3
        }
        
        insert_index = 0
        for i, queued_task in enumerate(self.task_queue):
            if priority_order[task.priority] <= priority_order[queued_task.priority]:
                insert_index = i
                break
            insert_index = i + 1
        
        self.task_queue.insert(insert_index, task)
    
    def _process_queue(self):
        """Process task queue"""
        while (len(self.running_tasks) < self.max_workers and 
               self.task_queue and self._can_run_next_task()):
            
            task = self.task_queue.pop(0)
            
            # Check dependencies
            if not self._check_dependencies(task):
                # Re-queue for later
                self.task_queue.append(task)
                break
            
            # Start task execution
            asyncio.create_task(self._execute_task(task))
    
    def _can_run_next_task(self) -> bool:
        """Check if next task can run"""
        if not self.task_queue:
            return False
        
        next_task = self.task_queue[0]
        return self._check_dependencies(next_task)
    
    def _check_dependencies(self, task: Task) -> bool:
        """Check if task dependencies are satisfied"""
        for dep_id in task.dependencies:
            if dep_id not in self.completed_tasks:
                return False
            
            dep_task = self.completed_tasks[dep_id]
            if dep_task.status != TaskStatus.COMPLETED:
                return False
        
        return True
    
    async def _execute_task(self, task: Task):
        """Execute a task"""
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        self.running_tasks[task.id] = task
        
        # Create execution record
        execution = TaskExecution(task_id=task.id)
        self.task_executions[execution.execution_id] = execution
        
        try:
            # Execute task based on type
            result = await self._run_task_logic(task.task_type, execution)
            
            # Mark as completed
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()
            task.result = result
            execution.status = TaskStatus.COMPLETED
            execution.completed_at = datetime.now()
            execution.result = result
            
            # Move to completed
            self.completed_tasks[task.id] = task
            del self.running_tasks[task.id]
            
        except Exception as e:
            # Handle task failure
            error_msg = str(e)
            task.error = error_msg
            execution.error = error_msg
            execution.logs.append(f"Task failed: {error_msg}")
            
            if task.retry_count < task.max_retries:
                # Retry task
                task.status = TaskStatus.RETRYING
                task.retry_count += 1
                execution.status = TaskStatus.RETRYING
                execution.logs.append(f"Retrying task (attempt {task.retry_count})")
                
                # Re-queue with delay
                await asyncio.sleep(2 ** task.retry_count)  # Exponential backoff
                self._add_to_queue(task)
                
            else:
                # Mark as failed
                task.status = TaskStatus.FAILED
                execution.status = TaskStatus.FAILED
                self.completed_tasks[task.id] = task
                del self.running_tasks[task.id]
        
        # Process next tasks
        self._process_queue()
    
    async def _run_task_logic(self, task_type: str, execution: TaskExecution) -> Dict[str, Any]:
        """Run task logic based on type"""
        execution.logs.append(f"Starting task: {task_type}")
        
        if task_type == "send_email":
            return await self._send_email_task(execution)
        elif task_type == "process_data":
            return await self._process_data_task(execution)
        elif task_type == "generate_report":
            return await self._generate_report_task(execution)
        elif task_type == "cleanup_files":
            return await self._cleanup_files_task(execution)
        elif task_type == "backup_database":
            return await self._backup_database_task(execution)
        else:
            raise ValueError(f"Unknown task type: {task_type}")
    
    async def _send_email_task(self, execution: TaskExecution) -> Dict[str, Any]:
        """Send email task"""
        execution.logs.append("Connecting to email server...")
        await asyncio.sleep(1)
        
        execution.logs.append("Sending email...")
        await asyncio.sleep(2)
        
        execution.logs.append("Email sent successfully")
        return {"status": "sent", "recipients": 1, "timestamp": datetime.now().isoformat()}
    
    async def _process_data_task(self, execution: TaskExecution) -> Dict[str, Any]:
        """Process data task"""
        execution.logs.append("Loading data...")
        await asyncio.sleep(1)
        
        execution.logs.append("Processing 1000 records...")
        await asyncio.sleep(3)
        
        execution.logs.append("Data processing completed")
        return {"records_processed": 1000, "errors": 0, "timestamp": datetime.now().isoformat()}
    
    async def _generate_report_task(self, execution: TaskExecution) -> Dict[str, Any]:
        """Generate report task"""
        execution.logs.append("Collecting report data...")
        await asyncio.sleep(2)
        
        execution.logs.append("Generating PDF report...")
        await asyncio.sleep(2)
        
        execution.logs.append("Report generated")
        return {"report_type": "pdf", "pages": 10, "file_size": "2.5MB", "timestamp": datetime.now().isoformat()}
    
    async def _cleanup_files_task(self, execution: TaskExecution) -> Dict[str, Any]:
        """Cleanup files task"""
        execution.logs.append("Scanning for old files...")
        await asyncio.sleep(1)
        
        execution.logs.append("Deleting 50 old files...")
        await asyncio.sleep(1)
        
        execution.logs.append("Cleanup completed")
        return {"files_deleted": 50, "space_freed": "100MB", "timestamp": datetime.now().isoformat()}
    
    async def _backup_database_task(self, execution: TaskExecution) -> Dict[str, Any]:
        """Backup database task"""
        execution.logs.append("Starting database backup...")
        await asyncio.sleep(2)
        
        execution.logs.append("Creating backup file...")
        await asyncio.sleep(3)
        
        execution.logs.append("Backup completed")
        return {"backup_size": "500MB", "compression": "gzip", "timestamp": datetime.now().isoformat()}
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """Get task by ID"""
        if task_id in self.tasks:
            return self.tasks[task_id]
        elif task_id in self.running_tasks:
            return self.running_tasks[task_id]
        elif task_id in self.completed_tasks:
            return self.completed_tasks[task_id]
        return None
    
    def get_task_execution(self, execution_id: str) -> Optional[TaskExecution]:
        """Get task execution by ID"""
        return self.task_executions.get(execution_id)
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a task"""
        if task_id in self.task_queue:
            # Remove from queue
            self.task_queue = [t for t in self.task_queue if t.id != task_id]
            task = self.tasks[task_id]
            task.status = TaskStatus.CANCELLED
            return True
        elif task_id in self.running_tasks:
            # Cancel running task (in real implementation, handle cancellation properly)
            task = self.running_tasks[task_id]
            task.status = TaskStatus.CANCELLED
            return True
        
        return False
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        return {
            "pending_tasks": len(self.task_queue),
            "running_tasks": len(self.running_tasks),
            "completed_tasks": len(self.completed_tasks),
            "total_tasks": len(self.tasks),
            "active_workers": len(self.running_tasks),
            "max_workers": self.max_workers
        }

# Task Scheduler
class TaskScheduler:
    def __init__(self, task_queue: TaskQueue):
        self.task_queue = task_queue
        self.scheduled_tasks = {}
        self.is_running = False
    
    async def start(self):
        """Start the scheduler"""
        self.is_running = True
        while self.is_running:
            await self._check_scheduled_tasks()
            await asyncio.sleep(60)  # Check every minute
    
    async def stop(self):
        """Stop the scheduler"""
        self.is_running = False
    
    def add_scheduled_task(self, name: str, task_type: str, schedule_type: ScheduleType,
                          schedule_config: Dict[str, Any], is_active: bool = True) -> str:
        """Add scheduled task"""
        scheduled_task = ScheduledTask(
            name=name,
            task_type=task_type,
            schedule_type=schedule_type,
            schedule_config=schedule_config,
            is_active=is_active
        )
        
        # Calculate next run time
        scheduled_task.next_run = self._calculate_next_run(scheduled_task)
        
        self.scheduled_tasks[scheduled_task.id] = scheduled_task
        return scheduled_task.id
    
    async def _check_scheduled_tasks(self):
        """Check and run scheduled tasks"""
        now = datetime.now()
        
        for scheduled_task in self.scheduled_tasks.values():
            if not scheduled_task.is_active:
                continue
            
            if scheduled_task.next_run and scheduled_task.next_run <= now:
                # Run the task
                task_id = self.task_queue.add_task(
                    name=scheduled_task.name,
                    task_type=scheduled_task.task_type
                )
                
                # Update scheduled task
                scheduled_task.last_run = now
                scheduled_task.run_count += 1
                
                # Calculate next run
                if scheduled_task.schedule_type == ScheduleType.RECURRING:
                    scheduled_task.next_run = self._calculate_next_run(scheduled_task)
                elif scheduled_task.schedule_type == ScheduleType.ONCE:
                    scheduled_task.is_active = False
                    scheduled_task.next_run = None
    
    def _calculate_next_run(self, scheduled_task: ScheduledTask) -> Optional[datetime]:
        """Calculate next run time"""
        if scheduled_task.schedule_type == ScheduleType.ONCE:
            return datetime.fromisoformat(scheduled_task.schedule_config.get("run_at"))
        
        elif scheduled_task.schedule_type == ScheduleType.RECURRING:
            interval_minutes = scheduled_task.schedule_config.get("interval_minutes", 60)
            last_run = scheduled_task.last_run or datetime.now()
            return last_run + timedelta(minutes=interval_minutes)
        
        elif scheduled_task.schedule_type == ScheduleType.CRON:
            # Simplified cron handling (in real implementation, use cron parser)
            hour = scheduled_task.schedule_config.get("hour", 0)
            minute = scheduled_task.config.get("minute", 0)
            
            now = datetime.now()
            next_run = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            if next_run <= now:
                next_run += timedelta(days=1)
            
            return next_run
        
        return None

# Initialize components
task_queue = TaskQueue()
scheduler = TaskScheduler(task_queue)

# Start scheduler in background
@app.on_event("startup")
async def startup_event():
    """Start task scheduler"""
    asyncio.create_task(scheduler.start())

@app.on_event("shutdown")
async def shutdown_event():
    """Stop task scheduler"""
    await scheduler.stop()

# API Endpoints
@app.post("/tasks")
async def create_task(name: str, task_type: str, priority: TaskPriority = TaskPriority.NORMAL,
                    max_retries: int = 3, timeout_seconds: int = 300,
                    dependencies: List[str] = None):
    """Create and queue a task"""
    task_id = task_queue.add_task(
        name=name,
        task_type=task_type,
        priority=priority,
        max_retries=max_retries,
        timeout_seconds=timeout_seconds,
        dependencies=dependencies
    )
    
    return {"task_id": task_id, "message": "Task queued successfully"}

@app.get("/tasks/{task_id}")
async def get_task(task_id: str):
    """Get task status"""
    task = task_queue.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task.dict()

@app.post("/tasks/{task_id}/cancel")
async def cancel_task(task_id: str):
    """Cancel a task"""
    success = task_queue.cancel_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found or cannot be cancelled")
    
    return {"message": "Task cancelled successfully"}

@app.get("/tasks/execution/{execution_id}")
async def get_task_execution(execution_id: str):
    """Get task execution details"""
    execution = task_queue.get_task_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    
    return execution.dict()

@app.get("/tasks/queue/stats")
async def get_queue_stats():
    """Get queue statistics"""
    return task_queue.get_queue_stats()

@app.post("/tasks/scheduled")
async def create_scheduled_task(name: str, task_type: str, schedule_type: ScheduleType,
                              schedule_config: Dict[str, Any], is_active: bool = True):
    """Create scheduled task"""
    task_id = scheduler.add_scheduled_task(
        name=name,
        task_type=task_type,
        schedule_type=schedule_type,
        schedule_config=schedule_config,
        is_active=is_active
    )
    
    return {"scheduled_task_id": task_id, "message": "Scheduled task created"}

@app.get("/tasks/scheduled")
async def list_scheduled_tasks():
    """List all scheduled tasks"""
    return {"scheduled_tasks": [task.dict() for task in scheduler.scheduled_tasks.values()]}

# Demo endpoints
@app.post("/demo/create-batch-tasks")
async def create_batch_tasks():
    """Create multiple demo tasks"""
    
    task_ids = []
    
    # Create independent tasks
    tasks = [
        {"name": "Send Welcome Email", "task_type": "send_email", "priority": TaskPriority.HIGH},
        {"name": "Process User Data", "task_type": "process_data", "priority": TaskPriority.NORMAL},
        {"name": "Generate Daily Report", "task_type": "generate_report", "priority": TaskPriority.NORMAL},
        {"name": "Cleanup Old Files", "task_type": "cleanup_files", "priority": TaskPriority.LOW},
        {"name": "Backup Database", "task_type": "backup_database", "priority": TaskPriority.CRITICAL}
    ]
    
    for task_data in tasks:
        task_id = task_queue.add_task(**task_data)
        task_ids.append(task_id)
    
    return {
        "message": f"Created {len(task_ids)} batch tasks",
        "task_ids": task_ids,
        "queue_stats": task_queue.get_queue_stats()
    }

@app.post("/demo/create-dependent-tasks")
async def create_dependent_tasks():
    """Create tasks with dependencies"""
    
    # Create tasks with dependencies
    task1_id = task_queue.add_task("Initial Data Load", "process_data", TaskPriority.HIGH)
    task2_id = task_queue.add_task("Process Data", "process_data", TaskPriority.NORMAL, dependencies=[task1_id])
    task3_id = task_queue.add_task("Generate Report", "generate_report", TaskPriority.NORMAL, dependencies=[task2_id])
    task4_id = task_queue.add_task("Send Report Email", "send_email", TaskPriority.NORMAL, dependencies=[task3_id])
    
    return {
        "message": "Created dependent task chain",
        "task_chain": [
            {"step": 1, "task_id": task1_id, "name": "Initial Data Load"},
            {"step": 2, "task_id": task2_id, "name": "Process Data", "depends_on": task1_id},
            {"step": 3, "task_id": task3_id, "name": "Generate Report", "depends_on": task2_id},
            {"step": 4, "task_id": task4_id, "name": "Send Report Email", "depends_on": task3_id}
        ]
    }

@app.post("/demo/create-scheduled-tasks")
async def create_demo_scheduled_tasks():
    """Create demo scheduled tasks"""
    
    scheduled_tasks = []
    
    # Daily backup
    backup_task_id = scheduler.add_scheduled_task(
        name="Daily Database Backup",
        task_type="backup_database",
        schedule_type=ScheduleType.RECURRING,
        schedule_config={"interval_minutes": 1440}  # 24 hours
    )
    scheduled_tasks.append({"id": backup_task_id, "name": "Daily Database Backup", "schedule": "Every 24 hours"})
    
    # Hourly cleanup
    cleanup_task_id = scheduler.add_scheduled_task(
        name="Hourly File Cleanup",
        task_type="cleanup_files",
        schedule_type=ScheduleType.RECURRING,
        schedule_config={"interval_minutes": 60}  # 1 hour
    )
    scheduled_tasks.append({"id": cleanup_task_id, "name": "Hourly File Cleanup", "schedule": "Every hour"})
    
    # Daily report
    report_task_id = scheduler.add_scheduled_task(
        name="Daily Report Generation",
        task_type="generate_report",
        schedule_type=ScheduleType.CRON,
        schedule_config={"hour": 9, "minute": 0}  # 9:00 AM daily
    )
    scheduled_tasks.append({"id": report_task_id, "name": "Daily Report Generation", "schedule": "9:00 AM daily"})
    
    return {
        "message": f"Created {len(scheduled_tasks)} scheduled tasks",
        "scheduled_tasks": scheduled_tasks
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced Background Tasks",
        "task_statuses": [s.value for s in TaskStatus],
        "task_priorities": [p.value for p in TaskPriority],
        "schedule_types": [s.value for s in ScheduleType],
        "endpoints": {
            "tasks": {
                "create": "POST /tasks",
                "get": "GET /tasks/{task_id}",
                "cancel": "POST /tasks/{task_id}/cancel",
                "execution": "GET /tasks/execution/{execution_id}",
                "stats": "GET /tasks/queue/stats"
            },
            "scheduled": {
                "create": "POST /tasks/scheduled",
                "list": "GET /tasks/scheduled"
            }
        },
        "demo": {
            "batch_tasks": "/demo/create-batch-tasks",
            "dependent_tasks": "/demo/create-dependent-tasks",
            "scheduled_tasks": "/demo/create-scheduled-tasks"
        },
        "features": [
            "Priority task queue",
            "Task dependencies",
            "Automatic retries",
            "Task scheduling",
            "Real-time monitoring",
            "Execution logging",
            "Worker management",
            "Background processing"
        ],
        "task_types": {
            "send_email": "Send email notifications",
            "process_data": "Process data records",
            "generate_report": "Generate reports",
            "cleanup_files": "Clean up old files",
            "backup_database": "Backup database"
        },
        "queue_concepts": {
            "priority_queue": "Tasks executed by priority",
            "dependencies": "Tasks wait for dependencies",
            "workers": "Concurrent task execution",
            "retries": "Automatic retry on failure"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
