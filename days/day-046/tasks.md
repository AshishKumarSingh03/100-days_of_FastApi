# Day 046 - Tasks

## Task 1: Event Loop Basics

Create simple async program:
1. Define multiple coroutines
2. Run with `asyncio.run()`
3. Add delays with `asyncio.sleep()`
4. Observe execution order

---

## Task 2: Task Management

Create and manage tasks:
1. Use `asyncio.create_task()`
2. Gather results with `asyncio.gather()`
3. Handle task exceptions
4. Cancel tasks gracefully

---

## Task 3: Timeout Implementation

Add timeout to slow operations:
```python
try:
    result = await asyncio.wait_for(
        slow_function(),
        timeout=5.0
    )
except asyncio.TimeoutError:
    # Handle timeout
    pass
```

---

## Task 4: Async Context Managers

Create custom async context manager:
1. Implement `__aenter__` and `__aexit__`
2. Manage resource lifecycle
3. Handle exceptions in exit
4. Use in your FastAPI app

---

## Task 5: Concurrent Execution Patterns

Implement different patterns:
1. **Gather**: Wait for all to complete
2. **As Completed**: Process as they finish
3. **First Complete**: Use first result
4. **All or Nothing**: Fail if any fails

---

## 🧪 Assignment

Build **Concurrent Data Fetcher**:

**Requirements:**
- Fetch data from 5+ APIs concurrently
- Implement timeout per request (10 seconds)
- Handle individual failures without stopping others
- Aggregate results when all complete
- Measure total execution time
- Compare sequential vs concurrent performance

**Example:**
```python
async def fetch_all_data():
    urls = [api1, api2, api3, api4, api5]
    tasks = [create_task(fetch(url)) for url in urls]
    
    # Wait for all with timeout
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Process successful, log failures
    return process_results(results)
```

---

## 🚀 Advanced Challenge

1. **Semaphore Control**: Limit concurrent tasks
2. **Priority Queue**: Process high-priority tasks first
3. **Retry Logic**: Auto-retry failed tasks with backoff
4. **Progress Tracking**: Report progress as tasks complete

**Next Day:** Task Scheduling & Concurrency Patterns
