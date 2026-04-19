"""
FastAPI application for Gunicorn + Uvicorn deployment demonstration
"""

from fastapi import FastAPI, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
import time
import uuid
import psutil
import asyncio
import logging
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="FastAPI Production App",
    description="Production FastAPI application with Gunicorn",
    version="1.0.0"
)

# Add middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Store data for demonstration
data_store: Dict[str, Any] = {}

@app.on_event("startup")
async def startup_event():
    """Application startup"""
    logger.info("FastAPI application starting up")
    # Initialize data
    for i in range(1, 11):
        data_store[f"user_{i}"] = {
            "id": i,
            "name": f"User {i}",
            "email": f"user{i}@example.com",
            "created_at": time.time()
        }

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown"""
    logger.info("FastAPI application shutting down")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "FastAPI Production Backend",
        "instance": uuid.uuid4(),
        "timestamp": time.time(),
        "worker_id": id(app)
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "memory_usage": psutil.virtual_memory().percent,
        "cpu_usage": psutil.cpu_percent(interval=0.1)
    }

@app.get("/ready")
async def readiness_check():
    """Readiness check for Kubernetes"""
    try:
        # Check if we can access our data store
        _ = len(data_store)
        return {
            "status": "ready",
            "timestamp": time.time(),
            "data_store_size": len(data_store)
        }
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={"status": "not ready", "error": str(e)}
        )

@app.get("/metrics")
async def metrics():
    """Application metrics for monitoring"""
    return {
        "memory": psutil.virtual_memory()._asdict(),
        "cpu": psutil.cpu_percent(interval=1),
        "disk": psutil.disk_usage('/')._asdict(),
        "load_avg": psutil.getloadavg(),
        "process_count": len(psutil.pids()),
        "data_store_items": len(data_store)
    }

@app.get("/load-test")
async def load_test():
    """Load testing endpoint"""
    # Simulate some work
    start_time = time.time()
    await asyncio.sleep(0.05)
    
    return {
        "instance_id": uuid.uuid4(),
        "process_time": time.time() - start_time,
        "timestamp": time.time(),
        "worker_id": id(app)
    }

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    """Get user by ID"""
    user_key = f"user_{user_id}"
    if user_key not in data_store:
        raise HTTPException(status_code=404, detail="User not found")
    
    return data_store[user_key]

@app.get("/users")
async def list_users():
    """List all users"""
    return {"users": list(data_store.values())}

@app.post("/users")
async def create_user(request: Request):
    """Create new user"""
    data = await request.json()
    
    # Generate new ID
    new_id = max(int(k.split('_')[1]) for k in data_store.keys()) + 1
    user_key = f"user_{new_id}"
    
    new_user = {
        "id": new_id,
        "name": data.get("name", f"User {new_id}"),
        "email": data.get("email", f"user{new_id}@example.com"),
        "created_at": time.time()
    }
    
    data_store[user_key] = new_user
    logger.info(f"Created user: {new_id}")
    
    return new_user

@app.delete("/users/{user_id}")
async def delete_user(user_id: int):
    """Delete user"""
    user_key = f"user_{user_id}"
    if user_key not in data_store:
        raise HTTPException(status_code=404, detail="User not found")
    
    del data_store[user_key]
    logger.info(f"Deleted user: {user_id}")
    
    return {"message": "User deleted successfully"}

@app.get("/system-info")
async def system_info():
    """System information"""
    return {
        "platform": psutil.platform.platform(),
        "python_version": psutil.platform.python_version(),
        "cpu_count": psutil.cpu_count(),
        "memory_total": psutil.virtual_memory().total,
        "boot_time": psutil.boot_time(),
        "process_id": psutil.Process().pid
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
