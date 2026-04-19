# Day 009 - Async Basics (async/await in FastAPI)

🎯 **Objective**
Master asynchronous programming concepts in Python and FastAPI for building high-performance APIs.

📚 **Concepts Covered**
- async/await syntax
- Event loop fundamentals
- Coroutine functions vs regular functions
- Concurrent execution with asyncio.gather()
- Blocking vs non-blocking operations
- When to use async vs sync

🧠 **Theory**

## Why Async?

**Synchronous (Blocking):**
```python
@app.get("/users")
def get_users():
    # Each request blocks the next
    time.sleep(2)  # Blocks entire thread
    return users
```

One request at a time per worker.

**Asynchronous (Non-blocking):**
```python
@app.get("/users")
async def get_users():
    # Can handle other requests while waiting
    await asyncio.sleep(2)
    return users
```

Handles thousands of concurrent connections.

## Event Loop

The event loop is the core of asyncio:
- Schedules coroutines for execution
- Manages I/O operations efficiently
- Switches between tasks during waits

```python
import asyncio

async def main():
    # Run multiple tasks concurrently
    results = await asyncio.gather(
        fetch_data(1),
        fetch_data(2),
        fetch_data(3)
    )

asyncio.run(main())
```

## Async Patterns in FastAPI

**Concurrent Database Queries:**
```python
async def get_user_with_posts(user_id: int):
    user, posts = await asyncio.gather(
        get_user(user_id),
        get_posts_by_user(user_id)
    )
    user.posts = posts
    return user
```

**Timeout Handling:**
```python
from asyncio import wait_for

try:
    result = await wait_for(slow_operation(), timeout=5.0)
except asyncio.TimeoutError:
    raise HTTPException(504, "Operation timed out")
```

## Blocking Operations Problem

**DON'T DO THIS:**
```python
async def get_data():
    time.sleep(2)  # ❌ Blocks event loop!
    return data
```

**DO THIS:**
```python
async def get_data():
    await asyncio.sleep(2)  # ✅ Non-blocking
    return data
```

For CPU-bound or blocking I/O:
```python
from fastapi import BackgroundTasks

def blocking_io():
    # Regular function
    time.sleep(2)

@app.get("/")
async def endpoint():
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, blocking_io)
```

🔍 **Real-World Context**

Async excels at:
- **I/O bound operations**: Database queries, API calls, file operations
- **High concurrency**: WebSockets, long-polling, streaming
- **Microservices**: Orchestrating multiple service calls

Avoid async for:
- CPU-intensive operations (use multiprocessing)
- Simple CRUD apps with low traffic
