"""
Example 2: Concurrent Operations
Demonstrates how to run multiple operations concurrently with asyncio.gather().
"""

from fastapi import FastAPI
import asyncio
import random
from typing import List, Dict

app = FastAPI()

async def fetch_data(source: str, delay: float = 1.0) -> Dict:
    """Simulate fetching data from external source"""
    await asyncio.sleep(delay)
    return {
        "source": source,
        "data": f"Data from {source}",
        "delay": delay
    }

async def fetch_user(user_id: int) -> Dict:
    """Simulate fetching user data"""
    await asyncio.sleep(0.5)
    return {
        "id": user_id,
        "name": f"User {user_id}",
        "email": f"user{user_id}@example.com"
    }

async def fetch_user_posts(user_id: int) -> List[Dict]:
    """Simulate fetching user posts"""
    await asyncio.sleep(0.8)
    return [
        {"id": 1, "title": "Post 1", "user_id": user_id},
        {"id": 2, "title": "Post 2", "user_id": user_id}
    ]

async def fetch_user_comments(user_id: int) -> List[Dict]:
    """Simulate fetching user comments"""
    await asyncio.sleep(0.3)
    return [
        {"id": 1, "text": "Comment 1", "user_id": user_id},
        {"id": 2, "text": "Comment 2", "user_id": user_id}
    ]

@app.get("/user/{user_id}/profile")
async def get_user_profile(user_id: int):
    """Get user profile with all data fetched concurrently"""
    # Run all operations concurrently
    user_data, posts_data, comments_data = await asyncio.gather(
        fetch_user(user_id),
        fetch_user_posts(user_id),
        fetch_user_comments(user_id)
    )
    
    return {
        "user": user_data,
        "posts": posts_data,
        "comments": comments_data,
        "total_time": "Concurrent execution"
    }

@app.get("/multiple-sources")
async def get_multiple_sources():
    """Fetch data from multiple sources concurrently"""
    sources = ["database", "cache", "external-api", "file-system"]
    
    # Create tasks with random delays to simulate real-world scenarios
    tasks = [
        fetch_data(source, random.uniform(0.5, 2.0))
        for source in sources
    ]
    
    results = await asyncio.gather(*tasks)
    
    return {
        "sources": results,
        "total_sources": len(sources)
    }

@app.get("/sequential-vs-concurrent")
async def compare_sequential_concurrent():
    """Compare sequential vs concurrent execution"""
    operations = [
        ("database", 1.0),
        ("api", 0.8),
        ("cache", 0.3)
    ]
    
    # Sequential execution
    start_time = asyncio.get_event_loop().time()
    for source, delay in operations:
        await fetch_data(source, delay)
    sequential_time = asyncio.get_event_loop().time() - start_time
    
    # Concurrent execution
    start_time = asyncio.get_event_loop().time()
    await asyncio.gather(
        *[fetch_data(source, delay) for source, delay in operations]
    )
    concurrent_time = asyncio.get_event_loop().time() - start_time
    
    return {
        "sequential_time": f"{sequential_time:.2f}s",
        "concurrent_time": f"{concurrent_time:.2f}s",
        "speedup": f"{sequential_time/concurrent_time:.2f}x",
        "operations": [op[0] for op in operations]
    }

# To run: uvicorn concurrent_operations:app --reload
