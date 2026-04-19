"""
Day 059 Solution: Advanced API Caching Strategies
Demonstrates sophisticated caching patterns and cache management.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import json
import hashlib

app = FastAPI(
    title="Advanced API Caching Strategies",
    description="Sophisticated caching patterns and cache management demonstration",
    version="1.0.0"
)

# Enums
class CacheType(str, Enum):
    MEMORY = "memory"
    REDIS = "redis"
    MEMCACHED = "memcached"
    DISTRIBUTED = "distributed"

class CacheStrategy(str, Enum):
    CACHE_ASIDE = "cache_aside"
    READ_THROUGH = "read_through"
    WRITE_THROUGH = "write_through"
    WRITE_BEHIND = "write_behind"
    REFRESH_AHEAD = "refresh_ahead"

class EvictionPolicy(str, Enum):
    LRU = "lru"
    LFU = "lfu"
    FIFO = "fifo"
    RANDOM = "random"
    TTL = "ttl"

# Models
class CacheEntry(BaseModel):
    key: str
    value: Any
    created_at: datetime = Field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    access_count: int = 0
    last_accessed: datetime = Field(default_factory=datetime.now)
    size_bytes: int = 0
    tags: List[str] = []

class CacheConfig(BaseModel):
    name: str
    cache_type: CacheType
    strategy: CacheStrategy
    max_size_mb: int
    ttl_seconds: int
    eviction_policy: EvictionPolicy
    enabled: bool = True

class CacheStats(BaseModel):
    cache_name: str
    total_entries: int
    hit_count: int
    miss_count: int
    hit_rate: float
    memory_usage_mb: float
    eviction_count: int
    last_updated: datetime = Field(default_factory=datetime.now)

# Cache Implementations
class MemoryCache:
    def __init__(self, max_size_mb: int = 100, eviction_policy: EvictionPolicy = EvictionPolicy.LRU):
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.eviction_policy = eviction_policy
        self.entries = {}
        self.access_order = []
        self.hit_count = 0
        self.miss_count = 0
        self.eviction_count = 0
        self.current_size_bytes = 0
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key not in self.entries:
            self.miss_count += 1
            return None
        
        entry = self.entries[key]
        
        # Check expiration
        if entry.expires_at and datetime.now() > entry.expires_at:
            del self.entries[key]
            self.access_order.remove(key)
            self.current_size_bytes -= entry.size_bytes
            self.miss_count += 1
            return None
        
        # Update access tracking
        entry.access_count += 1
        entry.last_accessed = datetime.now()
        
        if self.eviction_policy == EvictionPolicy.LRU:
            # Move to end of access order
            self.access_order.remove(key)
            self.access_order.append(key)
        
        self.hit_count += 1
        return entry.value
    
    def set(self, key: str, value: Any, ttl_seconds: int = 3600) -> bool:
        """Set value in cache"""
        # Calculate size
        value_bytes = len(json.dumps(value, default=str))
        entry_size = len(key.encode()) + value_bytes + 100  # Overhead
        
        # Check if eviction needed
        if self.current_size_bytes + entry_size > self.max_size_bytes:
            self._evict_entries(entry_size)
        
        # Create entry
        expires_at = None
        if ttl_seconds > 0:
            expires_at = datetime.now() + timedelta(seconds=ttl_seconds)
        
        entry = CacheEntry(
            key=key,
            value=value,
            expires_at=expires_at,
            size_bytes=entry_size
        )
        
        # Update existing or add new
        if key in self.entries:
            old_entry = self.entries[key]
            self.current_size_bytes -= old_entry.size_bytes
            self.access_order.remove(key)
        
        self.entries[key] = entry
        self.access_order.append(key)
        self.current_size_bytes += entry_size
        
        return True
    
    def delete(self, key: str) -> bool:
        """Delete key from cache"""
        if key not in self.entries:
            return False
        
        entry = self.entries[key]
        del self.entries[key]
        self.access_order.remove(key)
        self.current_size_bytes -= entry.size_bytes
        
        return True
    
    def clear(self):
        """Clear all entries"""
        self.entries.clear()
        self.access_order.clear()
        self.current_size_bytes = 0
    
    def _evict_entries(self, required_space: int):
        """Evict entries based on policy"""
        while self.current_size_bytes + required_space > self.max_size_bytes and self.access_order:
            if self.eviction_policy == EvictionPolicy.LRU:
                # Remove least recently used
                key_to_evict = self.access_order[0]
            elif self.eviction_policy == EvictionPolicy.LFU:
                # Remove least frequently used
                key_to_evict = min(self.entries.keys(), 
                                  key=lambda k: self.entries[k].access_count)
            elif self.eviction_policy == EvictionPolicy.FIFO:
                # Remove first in
                key_to_evict = self.access_order[0]
            elif self.eviction_policy == EvictionPolicy.RANDOM:
                # Remove random entry
                import random
                key_to_evict = random.choice(self.access_order)
            else:
                key_to_evict = self.access_order[0]
            
            if key_to_evict in self.entries:
                entry = self.entries[key_to_evict]
                del self.entries[key_to_evict]
                self.access_order.remove(key_to_evict)
                self.current_size_bytes -= entry.size_bytes
                self.eviction_count += 1
    
    def get_stats(self) -> CacheStats:
        """Get cache statistics"""
        total_requests = self.hit_count + self.miss_count
        hit_rate = (self.hit_count / total_requests * 100) if total_requests > 0 else 0
        
        return CacheStats(
            cache_name="memory_cache",
            total_entries=len(self.entries),
            hit_count=self.hit_count,
            miss_count=self.miss_count,
            hit_rate=hit_rate,
            memory_usage_mb=self.current_size_bytes / (1024 * 1024),
            eviction_count=self.eviction_count
        )

class CacheManager:
    def __init__(self):
        self.caches = {}
        self.configs = {}
        self.stats = {}
    
    def create_cache(self, config: CacheConfig) -> str:
        """Create a new cache instance"""
        cache_id = config.name
        
        if config.cache_type == CacheType.MEMORY:
            cache = MemoryCache(
                max_size_mb=config.max_size_mb,
                eviction_policy=config.eviction_policy
            )
        else:
            # Simulate other cache types
            cache = MemoryCache(
                max_size_mb=config.max_size_mb,
                eviction_policy=config.eviction_policy
            )
        
        self.caches[cache_id] = cache
        self.configs[cache_id] = config
        
        return cache_id
    
    def get_cache(self, cache_id: str):
        """Get cache instance"""
        return self.caches.get(cache_id)
    
    def apply_strategy(self, cache_id: str, strategy: CacheStrategy, 
                    data_fetcher=None, data_updater=None):
        """Apply caching strategy"""
        cache = self.get_cache(cache_id)
        if not cache:
            return None
        
        if strategy == CacheStrategy.CACHE_ASIDE:
            return CacheAsideStrategy(cache, data_fetcher)
        elif strategy == CacheStrategy.READ_THROUGH:
            return ReadThroughStrategy(cache, data_fetcher)
        elif strategy == CacheStrategy.WRITE_THROUGH:
            return WriteThroughStrategy(cache, data_updater)
        elif strategy == CacheStrategy.WRITE_BEHIND:
            return WriteBehindStrategy(cache, data_updater)
        elif strategy == CacheStrategy.REFRESH_AHEAD:
            return RefreshAheadStrategy(cache, data_fetcher)
        
        return None
    
    def get_all_stats(self) -> Dict[str, CacheStats]:
        """Get statistics for all caches"""
        stats = {}
        for cache_id, cache in self.caches.items():
            stats[cache_id] = cache.get_stats()
        return stats

# Caching Strategies
class CacheAsideStrategy:
    def __init__(self, cache, data_fetcher):
        self.cache = cache
        self.data_fetcher = data_fetcher
    
    async def get(self, key: str):
        """Get data using cache-aside pattern"""
        # Try cache first
        cached_value = self.cache.get(key)
        if cached_value is not None:
            return {"source": "cache", "data": cached_value}
        
        # Fetch from data source
        if self.data_fetcher:
            fresh_data = await self.data_fetcher(key)
            if fresh_data is not None:
                self.cache.set(key, fresh_data)
            return {"source": "database", "data": fresh_data}
        
        return {"source": "none", "data": None}
    
    async def set(self, key: str, value: Any):
        """Set data in cache"""
        self.cache.set(key, value)
        return {"success": True}

class ReadThroughStrategy:
    def __init__(self, cache, data_fetcher):
        self.cache = cache
        self.data_fetcher = data_fetcher
    
    async def get(self, key: str):
        """Get data using read-through pattern"""
        # Always try cache first
        cached_value = self.cache.get(key)
        if cached_value is not None:
            return {"source": "cache", "data": cached_value}
        
        # Fetch from data source and cache it
        if self.data_fetcher:
            fresh_data = await self.data_fetcher(key)
            if fresh_data is not None:
                self.cache.set(key, fresh_data)
            return {"source": "database", "data": fresh_data}
        
        return {"source": "none", "data": None}

class WriteThroughStrategy:
    def __init__(self, cache, data_updater):
        self.cache = cache
        self.data_updater = data_updater
    
    async def set(self, key: str, value: Any):
        """Set data using write-through pattern"""
        # Update cache and data source
        self.cache.set(key, value)
        
        if self.data_updater:
            success = await self.data_updater(key, value)
            return {"success": success, "cache_updated": True}
        
        return {"success": True, "cache_updated": True}

class WriteBehindStrategy:
    def __init__(self, cache, data_updater):
        self.cache = cache
        self.data_updater = data_updater
        self.pending_writes = {}
    
    async def set(self, key: str, value: Any):
        """Set data using write-behind pattern"""
        # Update cache immediately
        self.cache.set(key, value)
        
        # Queue for async write to data source
        self.pending_writes[key] = value
        
        # Simulate async write
        asyncio.create_task(self._flush_write(key))
        
        return {"success": True, "write_behind": True}
    
    async def _flush_write(self, key: str):
        """Flush pending write to data source"""
        await asyncio.sleep(0.1)  # Simulate delay
        
        if key in self.pending_writes and self.data_updater:
            await self.data_updater(key, self.pending_writes[key])
            del self.pending_writes[key]

class RefreshAheadStrategy:
    def __init__(self, cache, data_fetcher):
        self.cache = cache
        self.data_fetcher = data_fetcher
        self.refresh_tasks = {}
    
    async def get(self, key: str, refresh_threshold_seconds: int = 300):
        """Get data with refresh-ahead pattern"""
        cached_value = self.cache.get(key)
        
        if cached_value is not None:
            # Check if refresh needed
            if key in self.cache.entries:
                entry = self.cache.entries[key]
                time_since_access = (datetime.now() - entry.last_accessed).total_seconds()
                
                if time_since_access > refresh_threshold_seconds:
                    # Schedule background refresh
                    if key not in self.refresh_tasks:
                        self.refresh_tasks[key] = asyncio.create_task(
                            self._refresh_data(key)
                        )
            
            return {"source": "cache", "data": cached_value}
        
        # Fetch and cache fresh data
        if self.data_fetcher:
            fresh_data = await self.data_fetcher(key)
            if fresh_data is not None:
                self.cache.set(key, fresh_data)
            return {"source": "database", "data": fresh_data}
        
        return {"source": "none", "data": None}
    
    async def _refresh_data(self, key: str):
        """Refresh data in background"""
        if self.data_fetcher:
            fresh_data = await self.data_fetcher(key)
            if fresh_data is not None:
                self.cache.set(key, fresh_data)
        
        # Clean up task reference
        if key in self.refresh_tasks:
            del self.refresh_tasks[key]

# Initialize cache manager
cache_manager = CacheManager()

# Create default cache configurations
default_cache_config = CacheConfig(
    name="default_cache",
    cache_type=CacheType.MEMORY,
    strategy=CacheStrategy.CACHE_ASIDE,
    max_size_mb=100,
    ttl_seconds=3600,
    eviction_policy=EvictionPolicy.LRU
)

cache_manager.create_cache(default_cache_config)

# Mock data fetcher/updater
async def mock_data_fetcher(key: str):
    """Mock data fetcher for demonstration"""
    # Simulate database lookup
    await asyncio.sleep(0.01)
    
    if key.startswith("user_"):
        user_id = key.split("_")[1]
        return {
            "id": user_id,
            "username": f"user_{user_id}",
            "email": f"user_{user_id}@example.com",
            "created_at": datetime.now().isoformat()
        }
    elif key.startswith("product_"):
        product_id = key.split("_")[1]
        return {
            "id": product_id,
            "name": f"Product {product_id}",
            "price": float(product_id) * 10.99,
            "category": "electronics"
        }
    
    return None

async def mock_data_updater(key: str, value: Any):
    """Mock data updater for demonstration"""
    # Simulate database update
    await asyncio.sleep(0.02)
    return True

# API Endpoints
@app.post("/cache/configs")
async def create_cache_config(name: str, cache_type: CacheType, strategy: CacheStrategy,
                           max_size_mb: int, ttl_seconds: int, eviction_policy: EvictionPolicy):
    """Create cache configuration"""
    config = CacheConfig(
        name=name,
        cache_type=cache_type,
        strategy=strategy,
        max_size_mb=max_size_mb,
        ttl_seconds=ttl_seconds,
        eviction_policy=eviction_policy
    )
    
    cache_id = cache_manager.create_cache(config)
    return {"cache_id": cache_id, "message": "Cache configuration created"}

@app.get("/cache/configs")
async def list_cache_configs():
    """List all cache configurations"""
    return {"configs": [config.dict() for config in cache_manager.configs.values()]}

@app.get("/cache/{cache_id}/stats")
async def get_cache_stats(cache_id: str):
    """Get cache statistics"""
    cache = cache_manager.get_cache(cache_id)
    if not cache:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    return cache.get_stats().dict()

@app.post("/cache/{cache_id}/get")
async def get_from_cache(cache_id: str, key: str):
    """Get value from cache"""
    cache = cache_manager.get_cache(cache_id)
    if not cache:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    value = cache.get(key)
    return {"key": key, "value": value, "found": value is not None}

@app.post("/cache/{cache_id}/set")
async def set_in_cache(cache_id: str, key: str, value: Any, ttl_seconds: int = 3600):
    """Set value in cache"""
    cache = cache_manager.get_cache(cache_id)
    if not cache:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    success = cache.set(key, value, ttl_seconds)
    return {"key": key, "success": success}

@app.delete("/cache/{cache_id}/{key}")
async def delete_from_cache(cache_id: str, key: str):
    """Delete key from cache"""
    cache = cache_manager.get_cache(cache_id)
    if not cache:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    success = cache.delete(key)
    return {"key": key, "deleted": success}

@app.post("/cache/{cache_id}/clear")
async def clear_cache(cache_id: str):
    """Clear all entries in cache"""
    cache = cache_manager.get_cache(cache_id)
    if not cache:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    cache.clear()
    return {"cache_id": cache_id, "message": "Cache cleared"}

@app.post("/cache/{cache_id}/strategy/{strategy_name}")
async def apply_cache_strategy(cache_id: str, strategy_name: str):
    """Apply caching strategy"""
    cache = cache_manager.get_cache(cache_id)
    if not cache:
        raise HTTPException(status_code=404, detail="Cache not found")
    
    try:
        strategy = CacheStrategy(strategy_name)
        strategy_instance = cache_manager.apply_strategy(
            cache_id, strategy, mock_data_fetcher, mock_data_updater
        )
        
        if strategy_instance:
            return {"cache_id": cache_id, "strategy": strategy_name, "applied": True}
        else:
            return {"cache_id": cache_id, "strategy": strategy_name, "applied": False}
    
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid strategy name")

# Demo endpoints
@app.post("/demo/cache-aside-demo")
async def cache_aside_demo():
    """Demonstrate cache-aside strategy"""
    strategy = cache_manager.apply_strategy(
        "default_cache", CacheStrategy.CACHE_ASIDE, mock_data_fetcher
    )
    
    # Test cache misses and hits
    test_keys = ["user_123", "user_456", "product_789"]
    results = []
    
    for key in test_keys:
        # First access - cache miss
        result1 = await strategy.get(key)
        results.append({
            "key": key,
            "access": 1,
            "source": result1["source"],
            "data": result1["data"]
        })
        
        # Second access - cache hit
        result2 = await strategy.get(key)
        results.append({
            "key": key,
            "access": 2,
            "source": result2["source"],
            "data": result2["data"]
        })
    
    cache_stats = cache_manager.get_cache("default_cache").get_stats()
    
    return {
        "message": "Cache-aside strategy demonstration",
        "results": results,
        "cache_stats": cache_stats.dict()
    }

@app.post("/demo/refresh-ahead-demo")
async def refresh_ahead_demo():
    """Demonstrate refresh-ahead strategy"""
    strategy = cache_manager.apply_strategy(
        "default_cache", CacheStrategy.REFRESH_AHEAD, mock_data_fetcher
    )
    
    # Pre-populate cache
    await strategy.set("user_123", {"id": "123", "username": "testuser"})
    
    # Access with refresh-ahead
    result1 = await strategy.get("user_123", refresh_threshold_seconds=1)
    
    # Wait a bit and access again
    await asyncio.sleep(2)
    result2 = await strategy.get("user_123", refresh_threshold_seconds=1)
    
    cache_stats = cache_manager.get_cache("default_cache").get_stats()
    
    return {
        "message": "Refresh-ahead strategy demonstration",
        "first_access": result1,
        "second_access": result2,
        "cache_stats": cache_stats.dict()
    }

@app.post("/demo/cache-performance-test")
async def cache_performance_test():
    """Test cache performance with different loads"""
    
    test_configs = [
        {"size_mb": 10, "policy": EvictionPolicy.LRU},
        {"size_mb": 10, "policy": EvictionPolicy.LFU},
        {"size_mb": 10, "policy": EvictionPolicy.FIFO}
    ]
    
    results = []
    
    for config in test_configs:
        # Create test cache
        test_cache_id = f"test_{config['policy'].value}"
        test_config = CacheConfig(
            name=test_cache_id,
            cache_type=CacheType.MEMORY,
            strategy=CacheStrategy.CACHE_ASIDE,
            max_size_mb=config["size_mb"],
            ttl_seconds=3600,
            eviction_policy=config["policy"]
        )
        
        cache_manager.create_cache(test_config)
        cache = cache_manager.get_cache(test_cache_id)
        
        # Performance test
        start_time = datetime.now()
        
        # Set operations
        for i in range(1000):
            cache.set(f"key_{i}", f"value_{i}")
        
        # Get operations
        hit_count = 0
        for i in range(1000):
            value = cache.get(f"key_{i}")
            if value is not None:
                hit_count += 1
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        stats = cache.get_stats()
        
        results.append({
            "policy": config["policy"].value,
            "size_mb": config["size_mb"],
            "operations": 2000,
            "duration_seconds": duration,
            "ops_per_second": 2000 / duration,
            "hit_rate": stats.hit_rate,
            "memory_usage_mb": stats.memory_usage_mb,
            "evictions": stats.eviction_count
        })
    
    return {
        "message": "Cache performance test completed",
        "results": results
    }

@app.post("/demo/multi-level-caching")
async def multi_level_caching_demo():
    """Demonstrate multi-level caching"""
    
    # Create L1 cache (small, fast)
    l1_config = CacheConfig(
        name="l1_cache",
        cache_type=CacheType.MEMORY,
        strategy=CacheStrategy.CACHE_ASIDE,
        max_size_mb=10,
        ttl_seconds=300,
        eviction_policy=EvictionPolicy.LRU
    )
    cache_manager.create_cache(l1_config)
    
    # Create L2 cache (larger, slower)
    l2_config = CacheConfig(
        name="l2_cache",
        cache_type=CacheType.MEMORY,
        strategy=CacheStrategy.CACHE_ASIDE,
        max_size_mb=100,
        ttl_seconds=3600,
        eviction_policy=EvictionPolicy.LRU
    )
    cache_manager.create_cache(l2_config)
    
    l1_cache = cache_manager.get_cache("l1_cache")
    l2_cache = cache_manager.get_cache("l2_cache")
    
    # Test multi-level access
    key = "user_multi_level"
    test_results = []
    
    # First access - miss both levels
    l1_result = l1_cache.get(key)
    l2_result = l2_cache.get(key)
    
    # Simulate data fetch and populate L2
    data = await mock_data_fetcher(key)
    l2_cache.set(key, data)
    
    test_results.append({
        "step": 1,
        "action": "First access",
        "l1_hit": l1_result is not None,
        "l2_hit": l2_result is not None,
        "data_source": "database"
    })
    
    # Second access - hit L2, populate L1
    l1_result = l1_cache.get(key)
    l2_result = l2_cache.get(key)
    
    if l2_result:
        l1_cache.set(key, l2_result)
    
    test_results.append({
        "step": 2,
        "action": "Second access",
        "l1_hit": l1_result is not None,
        "l2_hit": l2_result is not None,
        "data_source": "l2_cache"
    })
    
    # Third access - hit L1
    l1_result = l1_cache.get(key)
    l2_result = l2_cache.get(key)
    
    test_results.append({
        "step": 3,
        "action": "Third access",
        "l1_hit": l1_result is not None,
        "l2_hit": l2_result is not None,
        "data_source": "l1_cache"
    })
    
    l1_stats = l1_cache.get_stats()
    l2_stats = l2_cache.get_stats()
    
    return {
        "message": "Multi-level caching demonstration",
        "results": test_results,
        "l1_stats": l1_stats.dict(),
        "l2_stats": l2_stats.dict()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Caching Strategies",
        "cache_types": [t.value for t in CacheType],
        "cache_strategies": [s.value for s in CacheStrategy],
        "eviction_policies": [p.value for p in EvictionPolicy],
        "endpoints": {
            "configs": {
                "create": "POST /cache/configs",
                "list": "GET /cache/configs"
            },
            "operations": {
                "get": "POST /cache/{cache_id}/get",
                "set": "POST /cache/{cache_id}/set",
                "delete": "DELETE /cache/{cache_id}/{key}",
                "clear": "POST /cache/{cache_id}/clear"
            },
            "monitoring": {
                "stats": "GET /cache/{cache_id}/stats"
            },
            "strategies": {
                "apply": "POST /cache/{cache_id}/strategy/{strategy_name}"
            }
        },
        "demo": {
            "cache_aside": "/demo/cache-aside-demo",
            "refresh_ahead": "/demo/refresh-ahead-demo",
            "performance_test": "/demo/cache-performance-test",
            "multi_level": "/demo/multi-level-caching"
        },
        "features": [
            "Multiple cache implementations",
            "Configurable eviction policies",
            "Caching strategies",
            "Performance monitoring",
            "Multi-level caching",
            "Cache statistics",
            "TTL support",
            "Background refresh"
        ],
        "caching_strategies": {
            "cache_aside": "Application manages cache explicitly",
            "read_through": "Cache updated on read misses",
            "write_through": "Cache updated on writes",
            "write_behind": "Async write to data source",
            "refresh_ahead": "Proactive cache refresh"
        },
        "eviction_policies": {
            "lru": "Least Recently Used",
            "lfu": "Least Frequently Used",
            "fifo": "First In, First Out",
            "random": "Random selection",
            "ttl": "Time To Live expiration"
        },
        "performance_considerations": {
            "hit_rate": "Percentage of cache hits",
            "memory_usage": "Cache memory consumption",
            "eviction_overhead": "Cost of evicting entries",
            "network_latency": "Impact of cache location"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
