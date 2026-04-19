# Day 053 - Tasks

## Task 1: Cache-Aside Pattern

Implement lazy loading cache:
1. Check cache first
2. On miss, load from source
3. Populate cache with TTL
4. Return data

---

## Task 2: Write-Through Cache

Update cache with source:
1. Update database
2. Immediately update cache
3. Ensure consistency
4. Test read-after-write

---

## Task 3: Cache Invalidation

Invalidate stale caches:
1. Delete on update
2. Delete on delete 😄
3. Pattern-based deletion
4. Versioned keys approach

---

## Task 4: Prevent Cache Stampede

Use locking:
1. Lock during regeneration
2. Single worker rebuilds
3. Others wait briefly
4. Verify no duplicate work

---

## Task 5: Multi-Level Cache

Two-tier caching:
1. L1: In-memory (fastest, small)
2. L2: Redis (fast, large)
3. L3: Database (slow, persistent)
4. Cascade through levels

---

## 🧪 Assignment

Build **Intelligent Caching Layer**:

**Requirements:**
- Decorator-based caching:
  ```python
  @cache(ttl=3600, key_prefix="user")
  async def get_user_profile(user_id):
      return await database.query(...)
  ```
- Smart cache key generation
- Automatic TTL based on data type:
  - User data: 1 hour
  - Config: 5 minutes
  - Analytics: 15 minutes
- Selective invalidation:
  - Invalidate user cache on profile update
  - Invalidate list cache on create/delete
- Cache metrics:
  - Hit rate percentage
  - Average latency saved
  - Memory usage
- Warm-up strategy for critical data

**Example decorator:**
```python
def cache(ttl=300, key_prefix="default"):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            key = f"{key_prefix}:{func.__name__}:{hash(args)}"
            
            cached = await redis.get(key)
            if cached:
                return json.loads(cached)
            
            result = await func(*args, **kwargs)
            await redis.setex(key, ttl, json.dumps(result))
            return result
        return wrapper
    return decorator
```

---

## 🚀 Advanced Challenge

1. **Predictive Caching**: Pre-cache based on usage patterns
2. **Adaptive TTL**: Adjust TTL based on change frequency
3. **Cache Warming**: Background refresh before expiry
4. **Distributed Cache**: Sync cache across multiple instances

**Next Day:** Performance Profiling & Optimization
