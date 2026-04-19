"""
Example 1: Basic Async/Await
Demonstrates fundamental async/await concepts in FastAPI.
"""

from fastapi import FastAPI
import asyncio
import time

app = FastAPI()

@app.get("/sync")
async def sync_endpoint():
    """Synchronous endpoint (blocking)"""
    time.sleep(2)  # Blocks the entire thread
    return {"message": "Sync operation completed", "time": "2 seconds"}

@app.get("/async")
async def async_endpoint():
    """Asynchronous endpoint (non-blocking)"""
    await asyncio.sleep(2)  # Non-blocking, can handle other requests
    return {"message": "Async operation completed", "time": "2 seconds"}

@app.get("/compare")
async def compare_sync_async():
    """Compare sync vs async performance"""
    start_time = time.time()
    
    # Sequential execution
    await asyncio.sleep(1)
    await asyncio.sleep(1)
    await asyncio.sleep(1)
    
    sequential_time = time.time() - start_time
    
    start_time = time.time()
    
    # Concurrent execution
    await asyncio.gather(
        asyncio.sleep(1),
        asyncio.sleep(1),
        asyncio.sleep(1)
    )
    
    concurrent_time = time.time() - start_time
    
    return {
        "sequential": f"{sequential_time:.2f}s",
        "concurrent": f"{concurrent_time:.2f}s",
        "improvement": f"{sequential_time/concurrent_time:.2f}x faster"
    }

# To run: uvicorn basic_async:app --reload
