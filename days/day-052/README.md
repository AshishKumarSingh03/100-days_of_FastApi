# Day 052 - Redis Setup & Integration

🎯 **Objective**
Learn to integrate Redis as a high-performance data store for caching, sessions, and real-time features.

📚 **Concepts Covered**
- Redis installation and setup
- Connection management (async)
- Basic operations (get/set/delete)
- Data structures (strings, hashes, lists, sets)
- Pub/Sub messaging
- Redis Streams intro

## Implementation

**Redis Installation:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install redis-server

# Start Redis
sudo systemctl start redis
sudo systemctl enable redis

# Test connection
redis-cli ping  # Should return PONG
```

**Async Redis Client (aioredis):**
```python
import asyncio
import aioredis

async def main():
    # Connect to Redis
    redis = await aioredis.from_url(
        "redis://localhost",
        port=6379,
        db=0,
        decode_responses=True
    )
    
    # Set value
    await redis.set("key", "value")
    
    # Get value
    value = await redis.get("key")
    print(f"Value: {value}")
    
    # Close connection
    await redis.close()

asyncio.run(main())
```

**Connection Pool:**
```python
redis_pool = aioredis.ConnectionPool.from_url(
    "redis://localhost",
    max_connections=50,
    decode_responses=True
)

redis = aioredis.Redis(connection_pool=redis_pool)
```

**Working with Hashes:**
```python
# Store user data
await redis.hset("user:1001", mapping={
    "name": "John Doe",
    "email": "john@example.com",
    "age": "30"
})

# Retrieve all fields
user_data = await redis.hgetall("user:1001")
print(user_data)  # {'name': 'John Doe', 'email': 'john@example.com', 'age': '30'}

# Get specific field
email = await redis.hget("user:1001", "email")
```

**Pub/Sub Messaging:**
```python
async def publisher(redis):
    for i in range(5):
        await redis.publish("channel", f"Message {i}")
        await asyncio.sleep(1)

async def subscriber(redis):
    pubsub = redis.pubsub()
    await pubsub.subscribe("channel")
    
    async for message in pubsub.listen():
        if message["type"] == "message":
            print(f"Received: {message['data']}")

# Run both concurrently
await asyncio.gather(
    publisher(redis),
    subscriber(redis)
)
```

🔍 **Real-World Context**
Caching layer, session storage, real-time analytics, leaderboards, message queues, rate limiting
