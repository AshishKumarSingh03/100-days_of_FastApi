# Day 048 - Tasks

## Task 1: Lock Protection

Protect shared state with locks:
1. Create counter with lock
2. Spawn 10 tasks incrementing counter
3. Verify final count is correct
4. Compare with unprotected version (should show race condition)

---

## Task 2: Semaphore Rate Limiter

Implement API rate limiter:
1. Semaphore allows max 10 concurrent requests
2. Make 100 API calls
3. Track how many run concurrently
4. Ensure never exceeds limit

---

## Task 3: Event Signaling

Coordinate tasks with events:
1. Task A waits for event
2. Task B sets event after work done
3. Multiple waiters for same event
4. Test ordering guarantees

---

## Task 4: Async Lock in FastAPI

Use lock in endpoint:
```python
lock = asyncio.Lock()

@app.post("/increment")
async def increment_counter():
    async with lock:
        # Critical section
        counter += 1
```

---

## Task 5: Prevent Deadlocks

Create scenario that could deadlock, then fix it:
1. Two locks, two tasks
2. Each needs both locks
3. Show deadlock potential
4. Fix with ordered acquisition

---

## 🧪 Assignment

Build **Thread-Safe Cache System**:

**Requirements:**
- Async cache with get/set/delete operations
- Lock protects all mutations
- Semaphore limits concurrent cache rebuilds
- Event signals when cache ready
- Track cache hits/misses
- TTL (time-to-live) for entries

**Test scenarios:**
- Concurrent reads (no lock needed)
- Concurrent writes (need lock)
- Cache stampede prevention (semaphore)
- Graceful refresh on expiry

---

## 🚀 Advanced Challenge

1. **Read-Write Lock**: Multiple readers OR single writer
2. **Timeout on Lock**: Don't wait forever for lock
3. **Reentrant Lock**: Same task can acquire multiple times
4. **Distributed Lock**: Redis-based cross-process locking

**Next Day:** Async HTTP Calls with httpx
