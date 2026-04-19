"""
FastAPI application for Nginx reverse proxy demonstration
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import time
import uuid
import psutil
import asyncio
from typing import Dict, Any

app = FastAPI(title="FastAPI Backend for Nginx")

# Store some data for demonstration
data_store: Dict[str, Any] = {}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "FastAPI Backend",
        "instance": uuid.uuid4(),
        "timestamp": time.time()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint for Nginx"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "uptime": psutil.boot_time()
    }

@app.get("/ready")
async def readiness_check():
    """Readiness check for Kubernetes/Nginx"""
    return {
        "status": "ready",
        "timestamp": time.time()
    }

@app.get("/load")
async def load_test():
    """Endpoint for testing load balancing"""
    # Simulate some work
    await asyncio.sleep(0.1)
    return {
        "instance": uuid.uuid4(),
        "processed_at": time.time(),
        "cpu_percent": psutil.cpu_percent()
    }

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    """Get user by ID (cached by Nginx)"""
    if user_id not in data_store:
        data_store[user_id] = {
            "id": user_id,
            "name": f"User {user_id}",
            "email": f"user{user_id}@example.com",
            "created_at": time.time()
        }
    
    return data_store[user_id]

@app.post("/users")
async def create_user(request: Request):
    """Create new user"""
    data = await request.json()
    user_id = len(data_store) + 1
    
    new_user = {
        "id": user_id,
        "name": data.get("name"),
        "email": data.get("email"),
        "created_at": time.time()
    }
    
    data_store[user_id] = new_user
    return new_user

@app.get("/products/{product_id}")
async def get_product(product_id: int):
    """Get product by ID (cached by Nginx)"""
    if product_id not in data_store:
        data_store[f"product_{product_id}"] = {
            "id": product_id,
            "name": f"Product {product_id}",
            "price": product_id * 10.0,
            "created_at": time.time()
        }
    
    return data_store[f"product_{product_id}"]

@app.get("/metrics")
async def metrics():
    """Application metrics"""
    return {
        "memory_usage": psutil.virtual_memory()._asdict(),
        "cpu_usage": psutil.cpu_percent(interval=1),
        "disk_usage": psutil.disk_usage('/')._asdict(),
        "active_connections": len(data_store)
    }

@app.get("/slow")
async def slow_endpoint():
    """Slow endpoint for testing timeouts"""
    await asyncio.sleep(2)
    return {"message": "This was slow"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
