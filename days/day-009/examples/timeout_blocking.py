"""
Example 3: Timeout and Blocking Operations
Demonstrates how to handle timeouts and blocking operations in async code.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from concurrent.futures import ThreadPoolExecutor
import asyncio
import time
import random

app = FastAPI()

# Example 1: Timeout handling
async def slow_operation(delay: float) -> str:
    """Operation that takes time"""
    await asyncio.sleep(delay)
    return f"Operation completed after {delay}s"

@app.get("/timeout-example")
async def timeout_example():
    """Demonstrate timeout with asyncio.wait_for"""
    try:
        # Operation takes 3 seconds, timeout is 2 seconds
        result = await asyncio.wait_for(
            slow_operation(3.0),
            timeout=2.0
        )
        return {"result": result, "timeout": False}
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Operation timed out after 2 seconds"
        )

@app.get("/timeout-with-retry")
async def timeout_with_retry():
    """Demonstrate timeout with retry logic"""
    max_retries = 3
    timeout = 1.0
    
    for attempt in range(max_retries):
        try:
            # Random delay to simulate unreliable operation
            delay = random.uniform(0.5, 2.0)
            result = await asyncio.wait_for(
                slow_operation(delay),
                timeout=timeout
            )
            return {
                "result": result,
                "attempt": attempt + 1,
                "success": True
            }
        except asyncio.TimeoutError:
            if attempt == max_retries - 1:
                raise HTTPException(
                    status_code=504,
                    detail=f"Operation failed after {max_retries} attempts"
                )
            await asyncio.sleep(0.5)  # Brief delay before retry

# Example 2: Handling blocking operations
def blocking_cpu_intensive(n: int) -> int:
    """CPU-intensive blocking operation"""
    total = 0
    for i in range(n):
        total += i * i
    return total

def blocking_io_operation(filename: str) -> str:
    """I/O-intensive blocking operation"""
    time.sleep(1)  # Simulate file I/O
    return f"Content of {filename}"

async def run_blocking_in_thread(operation_func, *args, **kwargs):
    """Run blocking operation in thread pool"""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, operation_func, *args, **kwargs)

@app.get("/blocking-cpu")
async def blocking_cpu_example():
    """Handle CPU-intensive blocking operation"""
    result = await run_blocking_in_thread(blocking_cpu_intensive, 100000)
    return {
        "result": result,
        "message": "CPU-intensive operation completed in thread pool"
    }

@app.get("/blocking-io")
async def blocking_io_example():
    """Handle I/O-intensive blocking operation"""
    result = await run_blocking_in_thread(blocking_io_operation, "data.txt")
    return {
        "result": result,
        "message": "I/O operation completed in thread pool"
    }

# Example 3: Background tasks for long operations
def send_email_notification(email: str, message: str):
    """Simulate sending email (blocking operation)"""
    time.sleep(2)  # Simulate email sending delay
    print(f"Email sent to {email}: {message}")
    return f"Email sent to {email}"

@app.post("/send-notification")
async def send_notification(
    background_tasks: BackgroundTasks,
    email: str = "user@example.com",
    message: str = "Your operation completed"
):
    """Send notification in background"""
    # Add blocking operation to background tasks
    background_tasks.add_task(send_email_notification, email, message)
    
    return {
        "message": "Notification will be sent in background",
        "email": email
    }

# Example 4: Async context manager for resources
class DatabaseConnection:
    """Async context manager for database connection"""
    
    async def __aenter__(self):
        print("Opening database connection...")
        await asyncio.sleep(0.1)
        self.connection_id = random.randint(1000, 9999)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print(f"Closing database connection {self.connection_id}...")
        await asyncio.sleep(0.1)
    
    async def query(self, sql: str):
        """Execute query"""
        await asyncio.sleep(0.2)
        return f"Result of: {sql}"

@app.get("/context-manager")
async def context_manager_example():
    """Demonstrate async context manager"""
    
    async def execute_queries():
        async with DatabaseConnection() as db:
            result1 = await db.query("SELECT * FROM users")
            result2 = await db.query("SELECT * FROM posts")
            return [result1, result2]
    
    results = await execute_queries()
    return {"queries": results}

# Example 5: Async generator for streaming
async def generate_data(count: int, delay: float = 0.1):
    """Async generator for data streaming"""
    for i in range(count):
        await asyncio.sleep(delay)
        yield {"id": i, "data": f"Item {i}"}

@app.get("/stream-data")
async def stream_data():
    """Stream data using async generator"""
    data = []
    async for item in generate_data(10, 0.1):
        data.append(item)
    return {"streamed_data": data}

# Example 6: Race condition demonstration
@app.get("/race-condition")
async def race_condition_example():
    """Demonstrate async race conditions"""
    shared_counter = {"value": 0}
    
    async def increment_counter():
        for _ in range(1000):
            shared_counter["value"] += 1
            await asyncio.sleep(0.001)  # Small delay to increase race chance
    
    # Run multiple coroutines concurrently
    await asyncio.gather(
        increment_counter(),
        increment_counter(),
        increment_counter()
    )
    
    return {
        "final_value": shared_counter["value"],
        "expected": 3000,
        "race_condition": shared_counter["value"] != 3000
    }

# To run: uvicorn timeout_blocking:app --reload
