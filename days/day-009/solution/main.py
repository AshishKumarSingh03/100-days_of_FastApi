"""
Day 009 Solution: Async Basics (async/await in FastAPI)
Demonstrates comprehensive async programming patterns in FastAPI.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Optional
import asyncio
import time
import random
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

app = FastAPI(title="Async FastAPI Examples", description="Demonstrating async patterns")

# Models
class User(BaseModel):
    id: int
    name: str
    email: str

class Post(BaseModel):
    id: int
    title: str
    content: str
    user_id: int

class UserWithPosts(BaseModel):
    user: User
    posts: List[Post]

# Mock data
users_db = {
    1: User(id=1, name="Alice", email="alice@example.com"),
    2: User(id=2, name="Bob", email="bob@example.com"),
    3: User(id=3, name="Charlie", email="charlie@example.com")
}

posts_db = [
    Post(id=1, title="Post 1", content="Content 1", user_id=1),
    Post(id=2, title="Post 2", content="Content 2", user_id=1),
    Post(id=3, title="Post 3", content="Content 3", user_id=2),
    Post(id=4, title="Post 4", content="Content 4", user_id=2),
    Post(id=5, title="Post 5", content="Content 5", user_id=3)
]

# Async helper functions
async def simulate_database_delay(table: str, record_id: int, delay: float = 1.0) -> Dict:
    """Simulate database query with delay"""
    await asyncio.sleep(delay)
    
    if table == "users":
        return users_db.get(record_id)
    elif table == "posts":
        return [post for post in posts_db if post.user_id == record_id]
    return None

async def simulate_api_call(service: str, delay: float = 0.5) -> Dict:
    """Simulate external API call"""
    await asyncio.sleep(delay)
    return {
        "service": service,
        "response": f"Data from {service}",
        "timestamp": datetime.now().isoformat()
    }

async def simulate_slow_operation(delay: float = 2.0) -> str:
    """Simulate slow operation"""
    await asyncio.sleep(delay)
    return f"Operation completed after {delay}s"

# Blocking operation (for demonstration)
def blocking_cpu_intensive(n: int) -> int:
    """CPU-intensive blocking operation"""
    total = 0
    for i in range(n):
        total += i * i
    return total

# Sync wrapper for blocking operations
async def run_blocking_operation(operation_func, *args, **kwargs):
    """Run blocking operation in thread pool"""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, operation_func, *args, **kwargs)

# Endpoints demonstrating async patterns

@app.get("/sync-vs-async")
async def compare_sync_async():
    """Compare sync vs async execution"""
    start_time = time.time()
    
    # Sequential execution (slow)
    await simulate_database_delay("users", 1, 1.0)
    await simulate_database_delay("posts", 1, 1.0)
    await simulate_api_call("service1", 0.5)
    
    sequential_time = time.time() - start_time
    
    start_time = time.time()
    
    # Concurrent execution (fast)
    await asyncio.gather(
        simulate_database_delay("users", 1, 1.0),
        simulate_database_delay("posts", 1, 1.0),
        simulate_api_call("service1", 0.5)
    )
    
    concurrent_time = time.time() - start_time
    
    return {
        "sequential_time": f"{sequential_time:.2f}s",
        "concurrent_time": f"{concurrent_time:.2f}s",
        "speedup": f"{sequential_time/concurrent_time:.2f}x"
    }

@app.get("/users/{user_id}/posts", response_model=UserWithPosts)
async def get_user_with_posts(user_id: int):
    """Get user with their posts using concurrent queries"""
    # Run both queries concurrently
    user_result, posts_result = await asyncio.gather(
        simulate_database_delay("users", user_id, 0.5),
        simulate_database_delay("posts", user_id, 0.8)
    )
    
    if not user_result:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserWithPosts(user=user_result, posts=posts_result or [])

@app.get("/multiple-services")
async def call_multiple_services():
    """Call multiple external services concurrently"""
    services = ["user-service", "post-service", "comment-service", "analytics-service"]
    
    # Call all services concurrently
    results = await asyncio.gather(
        *[simulate_api_call(service, random.uniform(0.3, 1.0)) for service in services]
    )
    
    return {
        "services": results,
        "total_time": "Concurrent execution"
    }

@app.get("/timeout-example")
async def timeout_example():
    """Demonstrate timeout handling"""
    try:
        # Will timeout if operation takes longer than 2 seconds
        result = await asyncio.wait_for(
            simulate_slow_operation(3.0),  # 3 second operation
            timeout=2.0  # 2 second timeout
        )
        return {"result": result, "timeout": False}
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Operation timed out after 2 seconds"
        )

@app.get("/blocking-operation")
async def blocking_operation_example():
    """Handle blocking operations correctly"""
    # Run CPU-intensive operation in thread pool
    result = await run_blocking_operation(blocking_cpu_intensive, 1000000)
    
    return {
        "result": result,
        "message": "CPU-intensive operation completed in thread pool"
    }

@app.get("/background-task")
async def background_task_example(background_tasks: BackgroundTasks):
    """Demonstrate background tasks"""
    def send_notification_email(user_email: str, message: str):
        """Simulate sending email (blocking operation)"""
        time.sleep(2)  # Simulate email sending delay
        print(f"Email sent to {user_email}: {message}")
    
    # Add background task
    background_tasks.add_task(
        send_notification_email,
        "user@example.com",
        "Your operation completed successfully"
    )
    
    return {"message": "Email will be sent in background"}

@app.get("/async-generator")
async def async_generator_example():
    """Demonstrate async generators"""
    async def generate_numbers(count: int):
        for i in range(count):
            await asyncio.sleep(0.1)  # Simulate async work
            yield i
    
    numbers = []
    async for number in generate_numbers(10):
        numbers.append(number)
    
    return {"numbers": numbers}

@app.get("/race-condition")
async def race_condition_example():
    """Demonstrate async race conditions"""
    shared_resource = {"counter": 0}
    
    async def increment_counter():
        for _ in range(1000):
            shared_resource["counter"] += 1
            await asyncio.sleep(0.001)  # Small delay to increase race condition chance
    
    # Run multiple coroutines concurrently
    await asyncio.gather(
        increment_counter(),
        increment_counter(),
        increment_counter()
    )
    
    return {
        "final_counter": shared_resource["counter"],
        "expected": 3000,
        "race_condition": shared_resource["counter"] != 3000
    }

@app.get("/async-context-manager")
async def async_context_manager_example():
    """Demonstrate async context managers"""
    
    async def database_connection():
        """Async context manager for database connection"""
        print("Opening database connection...")
        await asyncio.sleep(0.1)
        
        try:
            yield {"connection": "active", "id": random.randint(1000, 9999)}
        finally:
            print("Closing database connection...")
            await asyncio.sleep(0.1)
    
    async with database_connection() as db:
        # Use database connection
        await asyncio.sleep(0.5)
        result = f"Query executed on connection {db['id']}"
    
    return {"result": result, "message": "Database connection closed"}

@app.get("/performance-comparison")
async def performance_comparison():
    """Compare performance of different async patterns"""
    iterations = 10
    
    # Test 1: Sequential async operations
    start = time.time()
    for i in range(iterations):
        await simulate_api_call(f"service-{i}", 0.1)
    sequential_time = time.time() - start
    
    # Test 2: Concurrent async operations
    start = time.time()
    await asyncio.gather(
        *[simulate_api_call(f"service-{i}", 0.1) for i in range(iterations)]
    )
    concurrent_time = time.time() - start
    
    # Test 3: Mixed operations
    start = time.time()
    tasks = []
    for i in range(iterations // 2):
        tasks.append(simulate_api_call(f"service-{i}", 0.1))
        tasks.append(run_blocking_operation(blocking_cpu_intensive, 10000))
    
    await asyncio.gather(*tasks)
    mixed_time = time.time() - start
    
    return {
        "iterations": iterations,
        "sequential_time": f"{sequential_time:.3f}s",
        "concurrent_time": f"{concurrent_time:.3f}s",
        "mixed_time": f"{mixed_time:.3f}s",
        "improvement": f"{sequential_time/concurrent_time:.2f}x faster with concurrency"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check with async operations"""
    # Check multiple services concurrently
    health_checks = await asyncio.gather(
        check_database_health(),
        check_external_service_health(),
        check_cache_health()
    )
    
    all_healthy = all(health_checks)
    
    return {
        "status": "healthy" if all_healthy else "unhealthy",
        "checks": {
            "database": health_checks[0],
            "external_service": health_checks[1],
            "cache": health_checks[2]
        },
        "timestamp": datetime.now().isoformat()
    }

async def check_database_health() -> bool:
    """Check database health"""
    await asyncio.sleep(0.1)
    return True  # Simulate healthy database

async def check_external_service_health() -> bool:
    """Check external service health"""
    await asyncio.sleep(0.2)
    return random.choice([True, True, False])  # Simulate occasional failure

async def check_cache_health() -> bool:
    """Check cache health"""
    await asyncio.sleep(0.05)
    return True  # Simulate healthy cache

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
