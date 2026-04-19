# Day 047 - Tasks

## Task 1: Semaphore Control

Implement rate-limited API caller:
1. Create semaphore with max_concurrent=5
2. Fetch from 20 URLs concurrently
3. Verify only 5 run at once
4. Compare with unlimited version

---

## Task 2: Producer-Consumer Queue

Build work queue system:
1. Create asyncio.Queue
2. Producer adds tasks to queue
3. Multiple consumers process tasks
4. Graceful shutdown when done

---

## Task 3: Periodic Background Task

Create scheduled task:
1. Run every N seconds
2. Handle exceptions without stopping
3. Track last run time
4. Add start/stop controls

---

## Task 4: Task Cancellation

Implement graceful cancellation:
1. Create long-running task
2. Cancel it mid-execution
3. Handle CancelledError properly
4. Cleanup resources on cancel

---

## Task 5: Worker Pool Pattern

Build fixed-size worker pool:
1. Create N worker tasks
2. Distribute work via queue
3. Workers process until queue empty
4. Shutdown all workers cleanly

---

## 🧪 Assignment

Build **Distributed Task Processor**:

**Requirements:**
- Producer generates tasks (e.g., image processing jobs)
- Queue distributes to workers
- 5 concurrent workers with semaphore
- Retry failed tasks (max 3 attempts)
- Track progress (pending/processing/completed/failed)
- Graceful shutdown on signal

**Metrics to track:**
- Tasks completed per minute
- Average processing time
- Failure rate
- Queue depth

---

## 🚀 Advanced Challenge

1. **Priority Queue**: Process urgent tasks first
2. **Dynamic Scaling**: Adjust workers based on queue size
3. **Task Dependencies**: Some tasks depend on others completing
4. **Circuit Breaker**: Stop processing if failure rate too high

**Next Day:** Concurrency Control (Semaphore, Locks)
