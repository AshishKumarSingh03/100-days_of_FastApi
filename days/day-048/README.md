# Day 048 - Concurrency Control (Semaphore, Locks)

🎯 **Objective**
Master synchronization primitives for controlling concurrent access to shared resources.

📚 **Concepts Covered**
- asyncio.Lock for mutual exclusion
- asyncio.Semaphore for limiting access
- asyncio.Event for signaling
- asyncio.Condition for complex coordination
- Race conditions and prevention
- Deadlock avoidance

## Implementation

**Lock for Shared State:**
```python
class Counter:
    def __init__(self):
        self.value = 0
        self.lock = asyncio.Lock()
    
    async def increment(self):
        async with self.lock:
            self.value += 1
            return self.value

async def worker(counter):
    for _ in range(1000):
        await counter.increment()

async def main():
    counter = Counter()
    workers = [asyncio.create_task(worker(counter)) for _ in range(10)]
    await asyncio.gather(*workers)
    print(f"Final count: {counter.value}")  # Should be 10000

asyncio.run(main())
```

**Event for Coordination:**
```python
async def waiter(event):
    print("Waiting for event...")
    await event.wait()
    print("Event occurred!")

async def setter(event):
    await asyncio.sleep(1)
    event.set()

async def main():
    event = asyncio.Event()
    await asyncio.gather(
        waiter(event),
        setter(event)
    )

asyncio.run(main())
```

🔍 **Real-World Context**
Database connection pools, cache invalidation, distributed locks, coordinated shutdowns
