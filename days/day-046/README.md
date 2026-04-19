# Day 046 - asyncio Deep Dive

🎯 **Objective**
Master Python's asyncio library for writing concurrent code with async/await syntax.

📚 **Concepts Covered**
- Event loop internals
- Coroutines and tasks
- Futures and awaitables
- Scheduling and execution
- Async context managers
- Common pitfalls and solutions

🧠 **Theory**

## Event Loop Fundamentals

The event loop is the heart of asyncio:
```python
import asyncio

async def main():
    print("Hello")
    await asyncio.sleep(1)
    print("World")

# Run the event loop
asyncio.run(main())
```

**What happens:**
1. `asyncio.run()` creates event loop
2. Schedules `main()` coroutine
3. Executes until completion
4. Cleans up on finish

## Task Creation & Management

```python
async def fetch_data(url):
    response = await httpx.get(url)
    return response.json()

async def main():
    # Create tasks
    task1 = asyncio.create_task(fetch_data("url1"))
    task2 = asyncio.create_task(fetch_data("url2"))
    
    # Wait for both to complete
    results = await asyncio.gather(task1, task2)
    
    # Or wait for first to complete
    done, pending = await asyncio.wait(
        [task1, task2], 
        return_when=asyncio.FIRST_COMPLETED
    )

asyncio.run(main())
```

## Timeout Handling

```python
async def slow_operation():
    await asyncio.sleep(10)
    return "done"

async def main():
    try:
        result = await asyncio.wait_for(
            slow_operation(), 
            timeout=5.0
        )
    except asyncio.TimeoutError:
        print("Operation timed out!")

asyncio.run(main())
```

## Async Context Managers

```python
class AsyncResource:
    async def __aenter__(self):
        self.resource = await acquire_resource()
        return self.resource
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.resource.close()

async def main():
    async with AsyncResource() as resource:
        await resource.do_something()

asyncio.run(main())
```

🔍 **Real-World Context**
Asyncio powers: High-performance web servers, real-time applications, microservices orchestration, IoT systems
