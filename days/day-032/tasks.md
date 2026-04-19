# Day 032 - Tasks

## Task 1: Basic Lifespan Setup

Implement lifespan manager:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    app.state.startup_time = datetime.utcnow()
    app.state.request_count = 0
    
    yield
    
    # Shutdown
    print(f"Uptime: {datetime.utcnow() - app.state.startup_time}")

app = FastAPI(lifespan=lifespan)
```

---

## Task 2: Database Connection

Manage DB lifecycle:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = create_async_engine(DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession)
    
    app.state.db = async_session
    
    yield
    
    await engine.dispose()
```

Test that DB is available in endpoints.

---

## Task 3: Multiple Services

Connect to multiple services:

1. PostgreSQL database
2. Redis cache
3. External API client
4. Message queue

All initialized on startup, cleaned on shutdown.

---

## Task 4: Share State Across Requests

Use app.state:

```python
@app.get("/stats")
async def get_stats(request: Request):
    return {
        "uptime": datetime.utcnow() - request.app.state.startup_time,
        "requests": request.app.state.request_count
    }

@app.middleware("http")
async def count_requests(request, call_next):
    request.app.state.request_count += 1
    return await call_next(request)
```

---

## Task 5: Graceful Shutdown

Handle cleanup properly:

1. Close all database connections
2. Cancel pending tasks
3. Flush logs/buffers
4. Disconnect from message queues
5. Unregister from service discovery

Test that shutdown completes without errors.

---

## 🧪 Assignment

Build **Complete Lifecycle Management**:

**Requirements:**
- Connect to PostgreSQL on startup
- Connect to Redis on startup
- Load configuration from file/env
- Initialize HTTP client pool
- Track uptime and request count
- Graceful shutdown of all resources
- Log startup/shutdown events

**Example:**
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load config
    config = load_config()
    app.state.config = config
    
    # Init DB
    db = await init_db(config.database_url)
    app.state.db = db
    
    # Init Redis
    redis = await aioredis.from_url(config.redis_url)
    app.state.redis = redis
    
    # Init HTTP client
    http = httpx.AsyncClient()
    app.state.http = http
    
    logger.info("Application started successfully")
    
    yield
    
    # Cleanup
    await http.aclose()
    await redis.close()
    await db.close()
    
    logger.info("Application shut down gracefully")
```

---

## 🚀 Advanced Challenge

1. **Health Check Endpoint**: Report status of all connections
2. **Warm-up Cache**: Pre-load data on startup
3. **Connection Pool Monitoring**: Track pool usage
4. **Zero-Downtime Restart**: Coordinate with load balancer

**Next Day:** Middleware Basics in FastAPI
