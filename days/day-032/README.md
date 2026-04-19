# Day 032 - Lifespan Events & Application Startup Logic

🎯 **Objective**
Master application lifecycle management using FastAPI's lifespan events for startup and shutdown logic.

📚 **Concepts Covered**
- Lifespan context manager
- Startup events (connecting to databases, loading config)
- Shutdown events (cleanup, closing connections)
- Background tasks during lifespan
- State sharing across requests
- Migration from old event handlers

🧠 **Theory**

## Lifespan Context Manager

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP
    print("Starting up...")
    app.state.db = await create_db_connection()
    app.state.redis = await create_redis_connection()
    app.state.config = load_config()
    
    yield  # Application runs here
    
    # SHUTDOWN
    print("Shutting down...")
    await app.state.db.close()
    await app.state.redis.close()

app = FastAPI(lifespan=lifespan)
```

## Common Use Cases

**Database Connection:**
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create connection pool
    engine = create_async_engine(DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession)
    
    # Store in app state
    app.state.db_session = async_session
    
    yield
    
    # Cleanup
    await engine.dispose()
```

**Loading ML Models:**
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load model once at startup
    model = load_ml_model("model.pkl")
    app.state.model = model
    
    yield
    
    # Cleanup if needed
    del app.state.model
```

**Scheduled Tasks:**
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start background scheduler
    scheduler = AsyncIOScheduler()
    scheduler.add_job(cleanup_task, 'interval', hours=1)
    scheduler.start()
    app.state.scheduler = scheduler
    
    yield
    
    # Stop scheduler
    scheduler.shutdown()
```

🔍 **Real-World Context**

Lifespan patterns in production:
- **Connection pools**: Database, Redis, HTTP clients
- **Cache warming**: Pre-load frequently accessed data
- **Model loading**: ML models, embeddings
- **Service discovery**: Register with consul/etcd
- **Health checks**: Start periodic health monitoring
