# Day 037 - Async Tasks vs Background Workers

🎯 **Objective**
Understand when to use async tasks, background tasks, or full task queues for different workloads.

📚 **Concepts Covered**
- Async concurrency patterns
- BackgroundTasks vs asyncio.create_task()
- When to use task queues (Celery, RQ)
- CPU-bound vs I/O-bound tasks
- Worker processes
- Task prioritization

## Comparison

**BackgroundTasks (FastAPI):**
```python
# Simple, runs in same process
# Good for: Quick fire-and-forget tasks
background_tasks.add_task(send_email, user.email)
```

**asyncio.create_task():**
```python
# Concurrent execution within event loop
# Good for: Multiple concurrent I/O operations
async def fetch_all():
    task1 = asyncio.create_task(fetch_users())
    task2 = asyncio.create_task(fetch_posts())
    await asyncio.gather(task1, task2)
```

**Task Queues (Celery/RQ):**
```python
# Separate worker processes
# Good for: Heavy, long-running, scheduled tasks
@celery.task
def process_video(video_id):
    # Hours of processing
    pass

process_video.delay(video_id)
```

## Decision Matrix

| Use Case | Solution |
|----------|----------|
| Send email after response | BackgroundTasks |
| Call 3 APIs concurrently | asyncio.gather() |
| Process uploaded video | Celery/RQ |
| Generate PDF report | BackgroundTasks (small) / Celery (large) |
| Scheduled cleanup job | Celery Beat / Cron |
| Real-time data processing | asyncio + WebSockets |

🔍 **Real-World Context**
Production systems use all three: BackgroundTasks for simple post-response tasks, asyncio for concurrent I/O, Celery for heavy processing
