"""
Day 024 Solution: Caching Strategies & Redis Integration
Demonstrates different caching strategies with Redis.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import json
import hashlib

app = FastAPI(
    title="Caching Strategies & Redis Integration",
    description="Advanced caching patterns with Redis",
    version="1.0.0"
)

# Enums
class CacheStrategy(str, Enum):
    WRITE_THROUGH = "write_through"
    WRITE_BEHIND = "write_behind"
    CACHE_ASIDE = "cache_aside"
    READ_THROUGH = "read_through"
    REFRESH_AHEAD = "refresh_ahead"

class CachePolicy(str, Enum):
    LRU = "lru"
    LFU = "lfu"
    FIFO = "fifo"
    RANDOM = "random"

# Models
class CacheItem(BaseModel):
    key: str
    value: Any
    ttl: Optional[int] = None
    created_at: datetime
    last_accessed: datetime
    access_count: int = 0

class CacheStats(BaseModel):
    total_items: int
    hit_count: int
    miss_count: int
    hit_rate: float
    memory_usage: int

class CacheConfig(BaseModel):
    max_size: int = 1000
    default_ttl: int = 3600
    policy: CachePolicy = CachePolicy.LRU
    strategy: CacheStrategy = CacheStrategy.CACHE_ASIDE

# Mock Redis Cache System
class MockRedisCache:
    def __init__(self, config: CacheConfig):
        self.config = config
        self.cache = {}
        self.access_order = []  # For LRU
        self.access_frequency = {}  # For LFU
        self.hit_count = 0
        self.miss_count = 0
        self.memory_usage = 0
    
    def _generate_key(self, key: str) -> str:
        """Generate cache key with namespace"""
        return f"app:{hashlib.md5(key.encode()).hexdigest()}"
    
    def _evict_if_needed(self):
        """Evict items based on policy"""
        if len(self.cache) < self.config.max_size:
            return
        
        if self.config.policy == CachePolicy.LRU:
            # Remove least recently used
            if self.access_order:
                oldest_key = self.access_order.pop(0)
                if oldest_key in self.cache:
                    del self.cache[oldest_key]
                    self.memory_usage -= len(str(self.cache[oldest_key]))
        
        elif self.config.policy == CachePolicy.LFU:
            # Remove least frequently used
            if self.access_frequency:
                lfu_key = min(self.access_frequency.keys(), 
                           key=lambda k: self.access_frequency[k])
                if lfu_key in self.cache:
                    del self.cache[lfu_key]
                    del self.access_frequency[lfu_key]
                    self.memory_usage -= len(str(self.cache[lfu_key]))
        
        elif self.config.policy == CachePolicy.FIFO:
            # Remove first inserted
            first_key = next(iter(self.cache))
            del self.cache[first_key]
            self.memory_usage -= len(str(self.cache[first_key]))
        
        elif self.config.policy == CachePolicy.RANDOM:
            # Remove random item
            import random
            if self.cache:
                random_key = random.choice(list(self.cache.keys()))
                del self.cache[random_key]
                self.memory_usage -= len(str(self.cache[random_key]))
    
    def _update_access(self, key: str):
        """Update access tracking"""
        if self.config.policy == CachePolicy.LRU:
            if key in self.access_order:
                self.access_order.remove(key)
            self.access_order.append(key)
        
        elif self.config.policy == CachePolicy.LFU:
            self.access_frequency[key] = self.access_frequency.get(key, 0) + 1
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        cache_key = self._generate_key(key)
        
        if cache_key in self.cache:
            item = self.cache[cache_key]
            
            # Check TTL
            if item.ttl and (datetime.now() - item.created_at).total_seconds() > item.ttl:
                del self.cache[cache_key]
                self.miss_count += 1
                return None
            
            # Update access tracking
            item.last_accessed = datetime.now()
            item.access_count += 1
            self._update_access(cache_key)
            
            self.hit_count += 1
            return item.value
        
        self.miss_count += 1
        return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache"""
        cache_key = self._generate_key(key)
        
        # Evict if needed
        self._evict_if_needed()
        
        # Calculate TTL
        if ttl is None:
            ttl = self.config.default_ttl
        
        # Create cache item
        item = CacheItem(
            key=cache_key,
            value=value,
            ttl=ttl,
            created_at=datetime.now(),
            last_accessed=datetime.now()
        )
        
        # Update memory usage
        if cache_key in self.cache:
            self.memory_usage -= len(str(self.cache[cache_key]))
        
        self.cache[cache_key] = item
        self.memory_usage += len(str(value))
        
        # Update access tracking
        self._update_access(cache_key)
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        cache_key = self._generate_key(key)
        
        if cache_key in self.cache:
            self.memory_usage -= len(str(self.cache[cache_key]))
            del self.cache[cache_key]
            
            # Clean up tracking
            if cache_key in self.access_order:
                self.access_order.remove(cache_key)
            if cache_key in self.access_frequency:
                del self.access_frequency[cache_key]
            
            return True
        
        return False
    
    async def clear(self):
        """Clear all cache"""
        self.cache.clear()
        self.access_order.clear()
        self.access_frequency.clear()
        self.memory_usage = 0
    
    def get_stats(self) -> CacheStats:
        """Get cache statistics"""
        total_requests = self.hit_count + self.miss_count
        hit_rate = self.hit_count / total_requests if total_requests > 0 else 0
        
        return CacheStats(
            total_items=len(self.cache),
            hit_count=self.hit_count,
            miss_count=self.miss_count,
            hit_rate=hit_rate,
            memory_usage=self.memory_usage
        )

# Cache Service with Different Strategies
class CacheService:
    def __init__(self, cache: MockRedisCache, strategy: CacheStrategy):
        self.cache = cache
        self.strategy = strategy
        self.data_store = {}  # Mock database
    
    async def get_data(self, key: str) -> Optional[Any]:
        """Get data using configured strategy"""
        if self.strategy == CacheStrategy.CACHE_ASIDE:
            return await self._cache_aside_get(key)
        elif self.strategy == CacheStrategy.READ_THROUGH:
            return await self._read_through_get(key)
        else:
            return await self._cache_aside_get(key)  # Default
    
    async def set_data(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set data using configured strategy"""
        if self.strategy == CacheStrategy.WRITE_THROUGH:
            await self._write_through_set(key, value, ttl)
        elif self.strategy == CacheStrategy.WRITE_BEHIND:
            await self._write_behind_set(key, value, ttl)
        else:
            await self._cache_aside_set(key, value, ttl)
    
    async def _cache_aside_get(self, key: str) -> Optional[Any]:
        """Cache-aside pattern: check cache first, then database"""
        # Try cache
        value = await self.cache.get(key)
        if value is not None:
            return value
        
        # Cache miss, get from database
        value = self.data_store.get(key)
        if value is not None:
            # Populate cache
            await self.cache.set(key, value)
        
        return value
    
    async def _cache_aside_set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Cache-aside pattern: update database, then cache"""
        # Update database
        self.data_store[key] = value
        
        # Update cache
        await self.cache.set(key, value, ttl)
    
    async def _read_through_get(self, key: str) -> Optional[Any]:
        """Read-through pattern: cache manages database reads"""
        # Try cache
        value = await self.cache.get(key)
        if value is not None:
            return value
        
        # Cache miss, cache reads from database
        value = self.data_store.get(key)
        if value is not None:
            await self.cache.set(key, value)
        
        return value
    
    async def _write_through_set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Write-through pattern: write to cache and database synchronously"""
        # Write to both
        await self.cache.set(key, value, ttl)
        self.data_store[key] = value
    
    async def _write_behind_set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Write-behind pattern: write to cache immediately, database later"""
        # Write to cache immediately
        await self.cache.set(key, value, ttl)
        
        # Simulate async database write
        asyncio.create_task(self._async_db_write(key, value))
    
    async def _async_db_write(self, key: str, value: Any):
        """Asynchronous database write"""
        await asyncio.sleep(0.1)  # Simulate delay
        self.data_store[key] = value
    
    async def invalidate(self, key: str):
        """Invalidate cache entry"""
        await self.cache.delete(key)

# Initialize cache systems
cache_configs = {
    "default": CacheConfig(),
    "lru_cache": CacheConfig(policy=CachePolicy.LRU, max_size=100),
    "lfu_cache": CacheConfig(policy=CachePolicy.LFU, max_size=100),
    "high_performance": CacheConfig(max_size=1000, default_ttl=7200)
}

caches = {name: MockRedisCache(config) for name, config in cache_configs.items()}
services = {name: CacheService(cache, CacheStrategy.CACHE_ASIDE) for name, cache in caches.items()}

# API Endpoints
@app.get("/cache/{cache_name}/get/{key}")
async def get_from_cache(cache_name: str, key: str):
    """Get value from specific cache"""
    if cache_name not in caches:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    service = services[cache_name]
    value = await service.get_data(key)
    
    if value is None:
        raise HTTPException(status_code=404, detail="Key not found in cache")
    
    return {"key": key, "value": value, "cache": cache_name}

@app.post("/cache/{cache_name}/set/{key}")
async def set_in_cache(cache_name: str, key: str, value: Any, ttl: Optional[int] = None):
    """Set value in specific cache"""
    if cache_name not in caches:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    service = services[cache_name]
    await service.set_data(key, value, ttl)
    
    return {"message": f"Key {key} set in cache {cache_name}"}

@app.delete("/cache/{cache_name}/delete/{key}")
async def delete_from_cache(cache_name: str, key: str):
    """Delete key from cache"""
    if cache_name not in caches:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    cache = caches[cache_name]
    success = await cache.delete(key)
    
    if not success:
        raise HTTPException(status_code=404, detail="Key not found in cache")
    
    return {"message": f"Key {key} deleted from cache {cache_name}"}

@app.get("/cache/{cache_name}/stats")
async def get_cache_stats(cache_name: str):
    """Get cache statistics"""
    if cache_name not in caches:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    cache = caches[cache_name]
    stats = cache.get_stats()
    
    return stats.dict()

@app.get("/caches/")
async def list_caches():
    """List all available caches"""
    return {
        "caches": list(caches.keys()),
        "configs": {name: config.dict() for name, config in cache_configs.items()}
    }

@app.post("/cache/{cache_name}/clear")
async def clear_cache(cache_name: str):
    """Clear specific cache"""
    if cache_name not in caches:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    cache = caches[cache_name]
    await cache.clear()
    
    return {"message": f"Cache {cache_name} cleared"}

# Demo endpoints
@app.post("/demo/populate-cache/{cache_name}")
async def populate_cache_demo(cache_name: str, count: int = 50):
    """Populate cache with sample data"""
    if cache_name not in caches:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    service = services[cache_name]
    
    # Add sample data
    sample_data = {}
    for i in range(count):
        key = f"item_{i}"
        value = {
            "id": i,
            "name": f"Sample Item {i}",
            "description": f"This is sample item number {i}",
            "timestamp": datetime.now().isoformat()
        }
        
        await service.set_data(key, value, ttl=3600)
        sample_data[key] = value
    
    stats = caches[cache_name].get_stats()
    
    return {
        "message": f"Populated {cache_name} with {count} items",
        "items_created": len(sample_data),
        "cache_stats": stats.dict()
    }

@app.post("/demo/performance-test/{cache_name}")
async def performance_test(cache_name: str, operations: int = 1000):
    """Test cache performance"""
    if cache_name not in caches:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    cache = caches[cache_name]
    service = services[cache_name]
    
    # Reset stats
    cache.hit_count = 0
    cache.miss_count = 0
    
    start_time = datetime.now()
    
    # Perform operations
    for i in range(operations):
        key = f"perf_test_{i % 100}"  # Repeat keys to test cache hits
        
        # Mix of gets and sets
        if i % 3 == 0:
            # Set operation
            await service.set_data(key, {"value": f"data_{i}"})
        else:
            # Get operation
            await service.get_data(key)
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    stats = cache.get_stats()
    
    return {
        "cache": cache_name,
        "operations": operations,
        "duration_seconds": duration,
        "operations_per_second": operations / duration,
        "cache_stats": stats.dict()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Caching Strategies & Redis Integration",
        "strategies": [s.value for s in CacheStrategy],
        "policies": [p.value for p in CachePolicy],
        "endpoints": {
            "get": "/cache/{cache_name}/get/{key}",
            "set": "/cache/{cache_name}/set/{key}",
            "delete": "/cache/{cache_name}/delete/{key}",
            "stats": "/cache/{cache_name}/stats",
            "list_caches": "/caches/",
            "clear": "/cache/{cache_name}/clear"
        },
        "demo": {
            "populate": "/demo/populate-cache/{cache_name}",
            "performance": "/demo/performance-test/{cache_name}"
        },
        "available_caches": list(caches.keys()),
        "features": [
            "Multiple caching strategies",
            "Cache eviction policies",
            "Performance monitoring",
            "TTL support",
            "Cache statistics"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
