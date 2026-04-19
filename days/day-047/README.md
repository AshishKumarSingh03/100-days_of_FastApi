# Day 047 - Task Scheduling & Concurrency Patterns

🎯 **Objective**
Learn advanced task scheduling and concurrency patterns for complex async workflows.

📚 **Concepts Covered**
- asyncio.Semaphore for limiting concurrency
- Producer-consumer pattern
- Task pools and worker queues
- Periodic task execution
- Cancellation and cleanup
- Deadlock prevention

## Implementation

**Semaphore for Rate Limiting:**
```python
class RateLimitedFetcher:
    def __init__(self, max_concurrent=10):
        self.semaphore = asyncio.Semaphore(max_concurrent)
    
    async def fetch(self, url):
        async with self.semaphore:
            return await self._do_fetch(url)
    
    async def _do_fetch(self, url):
        # Actual fetching logic
        pass
```

**Producer-Consumer Pattern:**
```python
async def producer(queue):
    for item in range(100):
        await queue.put(item)
    await queue.put(None)  # Sentinel

async def consumer(queue):
    while True:
        item = await queue.get()
        if item is None:
            break
        await process(item)
        queue.task_done()

async def main():
    queue = asyncio.Queue()
    producers = [asyncio.create_task(producer(queue)) for _ in range(3)]
    consumers = [asyncio.create_task(consumer(queue)) for _ in range(5)]
    
    await asyncio.gather(*producers)
    await queue.join()
    
    for _ in consumers:
        await queue.put(None)
    await asyncio.gather(*consumers)
```

**Periodic Tasks:**
```python
async def periodic_task(interval):
    while True:
        await do_something()
        await asyncio.sleep(interval)

# Start periodic task
asyncio.create_task(periodic_task(60))  # Every 60 seconds
```

🔍 **Real-World Context**
Rate-limited API calls, background job processing, real-time data pipelines, microservices coordination
