# Day 037 - Tasks

## Task 1: Compare Approaches

Implement same feature (email sending) using:
1. BackgroundTasks
2. asyncio.create_task()
3. Measure differences

---

## Task 2: Concurrent API Calls

Use asyncio.gather() to call multiple external APIs concurrently.

---

## Task 3: CPU-Bound Task

Test running CPU-intensive task - see it blocks event loop.

---

## Task 4: Offload to Thread Pool

Use `run_in_executor()` for CPU-bound tasks.

---

## Task 5: Setup Celery (Optional)

Install and configure Celery with Redis broker.

---

## 🧪 Assignment

Build **Task Processing System**:
- Light tasks → BackgroundTasks
- Concurrent I/O → asyncio
- Heavy processing → Celery queue
- Monitor task execution times
- Implement retry logic

**Next Day:** WebSockets Introduction
