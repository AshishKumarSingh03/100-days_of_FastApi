# Day 054 - Tasks

## Task 1: Basic Profiling

Use cProfile:
1. Profile a function
2. Identify slowest calls
3. Sort by cumulative time
4. Find optimization targets

---

## Task 2: Request Timing Middleware

Add timing to all requests:
1. Middleware captures start time
2. Calculate duration after response
3. Log endpoint + duration
4. Add X-Process-Time header

---

## Task 3: Memory Profiling

Profile memory usage:
1. Install memory_profiler
2. Profile memory-intensive function
3. Identify memory hogs
4. Optimize memory usage

---

## Task 4: Database Query Analysis

Profile database queries:
1. Enable SQL logging
2. Identify slow queries
3. Check for N+1 queries
4. Add indexes where needed

---

## Task 5: Async Performance

Profile async code:
1. Use py-spy or similar
2. Identify blocking calls in async
3. Find event loop bottlenecks
4. Optimize async patterns

---

## 🧪 Assignment

Build **Performance Monitoring Dashboard**:

**Requirements:**
- Real-time request metrics:
  - Average response time
  - P95/P99 latencies
  - Requests per second
  - Error rate percentage
- Per-endpoint breakdown:
  - Slowest endpoints
  - Most called endpoints
  - Memory usage per endpoint
- Historical tracking:
  - Store metrics in Redis
  - Time-series data (last hour, day, week)
  - Trend visualization
- Alerting:
  - Response time > threshold
  - Error rate spike
  - Memory usage warning
- Profiling endpoint:
  ```python
  @app.post("/profile/{endpoint_name}")
  async def run_profile(endpoint_name: str):
      # Make test request
      # Capture profiling data
      # Return flame graph or stats
  ```

**Example metrics collection:**
```python
class MetricsCollector:
    def __init__(self):
        self.redis = aioredis.from_url("redis://localhost")
    
    async def record_request(self, endpoint: str, duration: float, status: int):
        # Store in Redis sorted set
        await self.redis.zadd(
            f"metrics:{endpoint}:latency",
            {time.time(): duration}
        )
        
        # Keep only last hour
        one_hour_ago = time.time() - 3600
        await self.redis.zremrangebyscore(
            f"metrics:{endpoint}:latency",
            "-inf",
            one_hour_ago
        )
    
    async def get_percentile(self, endpoint: str, percentile: float):
        # Calculate P95, P99 from stored data
        data = await self.redis.zrange(
            f"metrics:{endpoint}:latency",
            0, -1, withscores=True
        )
        # Calculate percentile...
```

---

## 🚀 Advanced Challenge

1. **Distributed Tracing**: Track requests across microservices
2. **Flame Graphs**: Visual representation of call stacks
3. **Anomaly Detection**: ML-based performance anomaly detection
4. **Auto-Scaling Triggers**: Scale based on performance metrics

**Next Day:** Mini Project - High-Performance API
