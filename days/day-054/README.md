# Day 054 - Performance Profiling & Optimization

🎯 **Objective**
Learn to profile FastAPI applications and optimize for maximum performance.

📚 **Concepts Covered**
- cProfile for CPU profiling
- async-profiler for async code
- Memory profiling
- Request timing analysis
- Database query optimization
- Bottleneck identification

## Implementation

**cProfile for CPU Profiling:**
```python
import cProfile
import pstats
import asyncio

async def slow_function():
    await asyncio.sleep(1)
    return sum(range(1000000))

def profile_async():
    profiler = cProfile.Profile()
    profiler.enable()
    
    asyncio.run(slow_function())
    
    profiler.disable()
    
    stats = pstats.Stats(profiler)
    stats.sort_stats('cumulative')
    stats.print_stats(10)

profile_async()
```

**Request Timing Middleware:**
```python
import time

@app.middleware("http")
async def profile_requests(request: Request, call_next):
    start = time.perf_counter()
    
    response = await call_next(request)
    
    duration = time.perf_counter() - start
    print(f"{request.method} {request.url.path}: {duration:.4f}s")
    
    # Add header
    response.headers["X-Process-Time"] = f"{duration:.4f}"
    
    return response
```

**Memory Profiling:**
```python
from memory_profiler import profile

@profile
def memory_intensive_function():
    data = []
    for i in range(10000):
        data.append({"id": i, "value": i * 2})
    return data
```

**Async Endpoint Profiling:**
```python
import asyncio
from functools import wraps

def profile_async_endpoint(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        import time
        start = time.perf_counter()
        
        result = await func(*args, **kwargs)
        
        duration = time.perf_counter() - start
        print(f"{func.__name__}: {duration:.4f}s")
        
        return result
    return wrapper

@app.get("/expensive")
@profile_async_endpoint
async def expensive_operation():
    await asyncio.sleep(2)
    return {"result": "done"}
```

🔍 **Real-World Context**
Production performance monitoring, identifying slow endpoints, memory leak detection, optimization prioritization
