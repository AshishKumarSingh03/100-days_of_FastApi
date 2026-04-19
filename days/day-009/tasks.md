# Day 009 - Tasks

## Task 1: Convert Sync to Async

Refactor synchronous code:

1. Take existing sync endpoints
2. Add `async` keyword to functions
3. Replace `time.sleep()` with `await asyncio.sleep()`
4. Test that endpoints still work

---

## Task 2: Concurrent Execution

Use `asyncio.gather()`:

1. Create endpoint that calls 3 external APIs
2. Call them sequentially (measure time)
3. Refactor to use `asyncio.gather()`
4. Compare execution times

```python
import asyncio
import httpx

async def fetch_data(url: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.json()

@app.get("/data")
async def get_all_data():
    results = await asyncio.gather(
        fetch_data("https://api.example.com/users"),
        fetch_data("https://api.example.com/posts"),
        fetch_data("https://api.example.com/comments")
    )
    return {"users": results[0], "posts": results[1], "comments": results[2]}
```

---

## Task 3: Timeout Handling

Add timeouts to slow operations:

1. Create intentionally slow endpoint
2. Wrap with `asyncio.wait_for()`
3. Handle `TimeoutError`
4. Return appropriate error to client

---

## Task 4: Avoid Blocking

Identify and fix blocking code:

1. Find `time.sleep()` in your code
2. Replace with `await asyncio.sleep()`
3. For CPU-bound tasks, use `run_in_executor()`
4. Verify event loop isn't blocked

---

## Task 5: Background Tasks

Use FastAPI BackgroundTasks:

1. Create endpoint that sends email after response
2. Use `BackgroundTasks` parameter
3. Task runs after response is sent
4. Test with logging

```python
from fastapi import BackgroundTasks

def send_email(email: str):
    # Simulate sending email
    print(f"Sending email to {email}")

@app.post("/send-newsletter")
async def send_newsletter(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email)
    return {"message": "Newsletter will be sent"}
```

---

## 🧪 Assignment

Build **Async Data Aggregator API**:

**Requirements:**
- Fetch data from multiple public APIs concurrently
- Use `asyncio.gather()` for parallel execution
- Implement timeout handling (max 5 seconds per API)
- Aggregate responses into single format
- Handle partial failures gracefully

**Example:** Fetch user data from:
- JSONPlaceholder (users)
- ReqRes (user details)
- RandomUser (profile pictures)

Combine all into unified user profile.

---

## 🚀 Advanced Challenge

1. **Semaphore Control**: Limit concurrent connections
2. **Retry Logic**: Auto-retry failed requests
3. **Circuit Breaker**: Stop calling failing APIs temporarily
4. **Progressive Response**: Stream partial results as they arrive

**Next Day:** Mini Project - In-Memory CRUD API
