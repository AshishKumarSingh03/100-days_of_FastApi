# Day 053 - Caching Strategies

🎯 **Objective**
Master caching patterns and strategies to dramatically improve API performance using Redis.

📚 **Concepts Covered**
- Cache-aside pattern
- Write-through caching
- Cache invalidation strategies
- TTL management
- Cache stampede prevention
- Multi-level caching

## Implementation

**Cache-Aside (Lazy Loading):**
```python
async def get_user(user_id):
    # Try cache first
    cached = await redis.get(f"user:{user_id}")
    if cached:
        return json.loads(cached)
    
    # Cache miss - load from DB
    user = await database.get_user(user_id)
    
    # Populate cache with TTL
    await redis.setex(
        f"user:{user_id}",
        3600,  # 1 hour TTL
        json.dumps(user)
    )
    
    return user
```

**Write-Through:**
```python
async def update_user(user_id, data):
    # Update database
    await database.update_user(user_id, data)
    
    # Update cache simultaneously
    await redis.setex(
        f"user:{user_id}",
        3600,
        json.dumps(data)
    )
    
    return data
```

**Cache Invalidation:**
```python
# Invalidate on update
async def delete_user_cache(user_id):
    await redis.delete(f"user:{user_id}")
    
# Invalidate all user-related caches
async def invalidate_user_caches(user_id):
    keys = await redis.keys(f"user:{user_id}:*")
    if keys:
        await redis.delete(*keys)
```

**Prevent Cache Stampede:**
```python
async def get_expensive_data(key):
    cached = await redis.get(key)
    if cached:
        return cached
    
    # Use lock to prevent multiple regenerations
    lock_key = f"lock:{key}"
    if await redis.set(lock_key, "1", nx=True, ex=10):
        try:
            # Only one worker regenerates
            data = await expensive_computation()
            await redis.setex(key, 3600, data)
            return data
        finally:
            await redis.delete(lock_key)
    else:
        # Wait for other worker to regenerate
        await asyncio.sleep(0.1)
        return await get_expensive_data(key)
```

🔍 **Real-World Context**
Database query caching, API response caching, computed results, frequently accessed configurations
