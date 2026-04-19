# Day 052 - Tasks

## Task 1: Install & Connect Redis

Setup Redis:
1. Install Redis server
2. Start Redis service
3. Test with redis-cli
4. Connect from Python with aioredis

---

## Task 2: Basic Operations

CRUD with Redis:
1. SET/GET string values
2. EXPIRE for TTL
3. DEL to remove keys
4. EXISTS to check existence

---

## Task 3: Hash Structures

Store complex objects:
1. HSET for user data
2. HGET to retrieve fields
3. HGETALL for all fields
4. HMSET for multiple updates

---

## Task 4: Lists & Queues

Implement queue with lists:
1. LPUSH to add items
2. RPOP to consume items
3. LLEN to check queue size
4. BRPOP for blocking pop

---

## Task 5: Pub/Sub Messaging

Real-time messaging:
1. Subscribe to channel
2. Publish messages
3. Receive in real-time
4. Unsubscribe when done

---

## 🧪 Assignment

Build **Session Management System**:

**Requirements:**
- Store user sessions in Redis
- Session data structure:
  ```python
  session_data = {
      "user_id": "123",
      "username": "john",
      "email": "john@example.com",
      "last_activity": "timestamp",
      "ip_address": "192.168.1.1"
  }
  ```
- TTL of 30 minutes (auto-expire)
- Refresh TTL on each access
- Delete session on logout
- Track active sessions per user
- List all active sessions

**FastAPI integration:**
```python
@app.middleware("http")
async def load_session(request: Request, call_next):
    session_id = request.cookies.get("session_id")
    if session_id:
        session = await redis.hgetall(f"session:{session_id}")
        if session:
            # Refresh TTL
            await redis.expire(f"session:{session_id}", 1800)
            request.state.user = session
    
    response = await call_next(request)
    return response
```

---

## 🚀 Advanced Challenge

1. **Distributed Locking**: Redis-based locks across instances
2. **Rate Limiting**: Token bucket algorithm with Redis
3. **Leaderboard**: Sorted sets for gaming scores
4. **Real-time Counter**: Atomic increments for page views

**Next Day:** Caching Strategies
