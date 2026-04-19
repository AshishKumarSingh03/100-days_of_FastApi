"""
Day 042 Solution: Distributed Caching & CDN Integration
Demonstrates distributed caching strategies and CDN integration patterns.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import hashlib

app = FastAPI(
    title="Distributed Caching & CDN Integration",
    description="Distributed caching and CDN integration demonstration",
    version="1.0.0"
)

# Enums
class CacheLevel(str, Enum):
    L1 = "l1"  # Memory cache
    L2 = "l2"  # Redis cache
    L3 = "l3"  # CDN cache
    DATABASE = "database"

class CacheStrategy(str, Enum):
    CACHE_ASIDE = "cache_aside"
    READ_THROUGH = "read_through"
    WRITE_THROUGH = "write_through"
    WRITE_BEHIND = "write_behind"
    REFRESH_AHEAD = "refresh_ahead"

class CDNProvider(str, Enum):
    CLOUDFLARE = "cloudflare"
    AWS_CLOUDFRONT = "aws_cloudfront"
    FASTLY = "fastly"
    AKAMAI = "akamai"

# Models
class CacheEntry(BaseModel):
    key: str
    value: Any
    ttl: int
    created_at: datetime
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    size_bytes: int = 0
    cache_level: CacheLevel

class CacheStats(BaseModel):
    total_entries: int
    hit_count: int
    miss_count: int
    hit_rate: float
    memory_usage: int
    eviction_count: int

class CDNConfig(BaseModel):
    provider: CDNProvider
    domain: str
    cache_ttl: int = 3600
    compression: bool = True
    https: bool = True
    custom_headers: Dict[str, str] = {}

class CacheInvalidation(BaseModel):
    pattern: str
    cache_levels: List[CacheLevel]
    reason: str
    timestamp: datetime = Field(default_factory=datetime.now)

# Memory Cache (L1)
class MemoryCache:
    def __init__(self, max_size: int = 1000):
        self.cache = {}
        self.max_size = max_size
        self.access_order = []
        self.hit_count = 0
        self.miss_count = 0
        self.eviction_count = 0
    
    def get(self, key: str) -> Optional[Any]:
        if key in self.cache:
            entry = self.cache[key]
            entry.access_count += 1
            entry.last_accessed = datetime.now()
            
            # Move to end (LRU)
            self.access_order.remove(key)
            self.access_order.append(key)
            
            self.hit_count += 1
            return entry.value
        
        self.miss_count += 1
        return None
    
    def set(self, key: str, value: Any, ttl: int = 300):
        # Evict if necessary
        if len(self.cache) >= self.max_size and key not in self.cache:
            self._evict_lru()
        
        entry = CacheEntry(
            key=key,
            value=value,
            ttl=ttl,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            cache_level=CacheLevel.L1,
            size_bytes=len(str(value).encode())
        )
        
        self.cache[key] = entry
        
        if key not in self.access_order:
            self.access_order.append(key)
        else:
            self.access_order.remove(key)
            self.access_order.append(key)
    
    def delete(self, key: str) -> bool:
        if key in self.cache:
            del self.cache[key]
            self.access_order.remove(key)
            return True
        return False
    
    def _evict_lru(self):
        if self.access_order:
            lru_key = self.access_order.pop(0)
            del self.cache[lru_key]
            self.eviction_count += 1
    
    def clear(self):
        self.cache.clear()
        self.access_order.clear()
    
    def get_stats(self) -> CacheStats:
        total_requests = self.hit_count + self.miss_count
        hit_rate = self.hit_count / total_requests if total_requests > 0 else 0
        
        return CacheStats(
            total_entries=len(self.cache),
            hit_count=self.hit_count,
            miss_count=self.miss_count,
            hit_rate=hit_rate,
            memory_usage=sum(entry.size_bytes for entry in self.cache.values()),
            eviction_count=self.eviction_count
        )

# Redis Cache (L2) - Mock Implementation
class RedisCache:
    def __init__(self):
        self.cache = {}
        self.hit_count = 0
        self.miss_count = 0
        self.expiry_times = {}
    
    async def get(self, key: str) -> Optional[Any]:
        # Check expiry
        if key in self.expiry_times and datetime.now() > self.expiry_times[key]:
            await self.delete(key)
            self.miss_count += 1
            return None
        
        if key in self.cache:
            self.hit_count += 1
            return self.cache[key]
        
        self.miss_count += 1
        return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600):
        self.cache[key] = value
        if ttl > 0:
            self.expiry_times[key] = datetime.now() + timedelta(seconds=ttl)
    
    async def delete(self, key: str) -> bool:
        deleted = key in self.cache
        if key in self.cache:
            del self.cache[key]
        if key in self.expiry_times:
            del self.expiry_times[key]
        return deleted
    
    def get_stats(self) -> CacheStats:
        total_requests = self.hit_count + self.miss_count
        hit_rate = self.hit_count / total_requests if total_requests > 0 else 0
        
        return CacheStats(
            total_entries=len(self.cache),
            hit_count=self.hit_count,
            miss_count=self.miss_count,
            hit_rate=hit_rate,
            memory_usage=sum(len(str(v).encode()) for v in self.cache.values()),
            eviction_count=0
        )

# CDN Manager
class CDNManager:
    def __init__(self):
        self.configs = {}
        self.cache_rules = {}
        self.invalidation_queue = []
    
    def configure_cdn(self, name: str, config: CDNConfig):
        """Configure CDN provider"""
        self.configs[name] = config
    
    def add_cache_rule(self, pattern: str, ttl: int, cache_level: CacheLevel):
        """Add caching rule"""
        self.cache_rules[pattern] = {
            "ttl": ttl,
            "cache_level": cache_level
        }
    
    async def invalidate(self, pattern: str, cache_levels: List[CacheLevel], reason: str):
        """Invalidate cache entries"""
        invalidation = CacheInvalidation(
            pattern=pattern,
            cache_levels=cache_levels,
            reason=reason
        )
        
        self.invalidation_queue.append(invalidation)
        
        # Simulate CDN invalidation
        await asyncio.sleep(0.1)
        
        return True
    
    def get_cache_rule(self, path: str) -> Optional[Dict[str, Any]]:
        """Get cache rule for path"""
        for pattern, rule in self.cache_rules.items():
            if pattern in path or path.endswith(pattern):
                return rule
        return None

# Distributed Cache Manager
class DistributedCacheManager:
    def __init__(self):
        self.l1_cache = MemoryCache()
        self.l2_cache = RedisCache()
        self.cdn_manager = CDNManager()
        self.strategy = CacheStrategy.CACHE_ASIDE
        self.cache_stats = {
            CacheLevel.L1: CacheStats(total_entries=0, hit_count=0, miss_count=0, hit_rate=0, memory_usage=0, eviction_count=0),
            CacheLevel.L2: CacheStats(total_entries=0, hit_count=0, miss_count=0, hit_rate=0, memory_usage=0, eviction_count=0),
            CacheLevel.L3: CacheStats(total_entries=0, hit_count=0, miss_count=0, hit_rate=0, memory_usage=0, eviction_count=0)
        }
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache hierarchy"""
        
        if self.strategy == CacheStrategy.CACHE_ASIDE:
            return await self._cache_aside_get(key)
        elif self.strategy == CacheStrategy.READ_THROUGH:
            return await self._read_through_get(key)
        else:
            return await self._cache_aside_get(key)
    
    async def set(self, key: str, value: Any, ttl: int = 300):
        """Set value in cache hierarchy"""
        
        if self.strategy == CacheStrategy.CACHE_ASIDE:
            await self._cache_aside_set(key, value, ttl)
        elif self.strategy == CacheStrategy.WRITE_THROUGH:
            await self._write_through_set(key, value, ttl)
        elif self.strategy == CacheStrategy.WRITE_BEHIND:
            await self._write_behind_set(key, value, ttl)
        else:
            await self._cache_aside_set(key, value, ttl)
    
    async def _cache_aside_get(self, key: str) -> Optional[Any]:
        """Cache-aside pattern"""
        
        # Try L1 cache
        value = self.l1_cache.get(key)
        if value is not None:
            return value
        
        # Try L2 cache
        value = await self.l2_cache.get(key)
        if value is not None:
            # Promote to L1
            self.l1_cache.set(key, value, 300)
            return value
        
        # Cache miss
        return None
    
    async def _cache_aside_set(self, key: str, value: Any, ttl: int):
        """Cache-aside set"""
        self.l1_cache.set(key, value, min(ttl, 300))  # L1 has shorter TTL
        await self.l2_cache.set(key, value, ttl)
    
    async def _read_through_get(self, key: str) -> Optional[Any]:
        """Read-through pattern"""
        # Similar to cache-aside but cache is managed by cache manager
        return await self._cache_aside_get(key)
    
    async def _write_through_set(self, key: str, value: Any, ttl: int):
        """Write-through pattern"""
        await self._cache_aside_set(key, value, ttl)
        # In real implementation, also write to database
    
    async def _write_behind_set(self, key: str, value: Any, ttl: int):
        """Write-behind pattern"""
        await self._cache_aside_set(key, value, ttl)
        # In real implementation, schedule database write
    
    async def invalidate(self, pattern: str, cache_levels: List[CacheLevel] = None):
        """Invalidate cache entries"""
        if cache_levels is None:
            cache_levels = [CacheLevel.L1, CacheLevel.L2]
        
        for level in cache_levels:
            if level == CacheLevel.L1:
                # Simple pattern matching for demo
                keys_to_delete = [k for k in self.l1_cache.cache.keys() if pattern in k]
                for key in keys_to_delete:
                    self.l1_cache.delete(key)
            
            elif level == CacheLevel.L2:
                keys_to_delete = [k for k in self.l2_cache.cache.keys() if pattern in k]
                for key in keys_to_delete:
                    await self.l2_cache.delete(key)
    
    def set_strategy(self, strategy: CacheStrategy):
        """Set caching strategy"""
        self.strategy = strategy
    
    def get_combined_stats(self) -> Dict[str, Any]:
        """Get combined cache statistics"""
        l1_stats = self.l1_cache.get_stats()
        l2_stats = self.l2_cache.get_stats()
        
        total_hits = l1_stats.hit_count + l2_stats.hit_count
        total_misses = l1_stats.miss_count + l2_stats.miss_count
        total_requests = total_hits + total_misses
        overall_hit_rate = total_hits / total_requests if total_requests > 0 else 0
        
        return {
            "strategy": self.strategy.value,
            "l1_cache": l1_stats.dict(),
            "l2_cache": l2_stats.dict(),
            "combined": {
                "total_hits": total_hits,
                "total_misses": total_misses,
                "overall_hit_rate": overall_hit_rate,
                "total_memory_usage": l1_stats.memory_usage + l2_stats.memory_usage
            }
        }

# Initialize distributed cache
cache_manager = DistributedCacheManager()

# API Endpoints
@app.get("/cache/{key}")
async def get_from_cache(key: str):
    """Get value from distributed cache"""
    value = await cache_manager.get(key)
    if value is None:
        raise HTTPException(status_code=404, detail="Key not found in cache")
    
    return {"key": key, "value": value}

@app.post("/cache/{key}")
async def set_in_cache(key: str, value: Any, ttl: int = 300):
    """Set value in distributed cache"""
    await cache_manager.set(key, value, ttl)
    return {"key": key, "ttl": ttl, "message": "Value cached successfully"}

@app.delete("/cache/{key}")
async def delete_from_cache(key: str):
    """Delete value from cache"""
    l1_deleted = cache_manager.l1_cache.delete(key)
    l2_deleted = await cache_manager.l2_cache.delete(key)
    
    return {
        "key": key,
        "l1_deleted": l1_deleted,
        "l2_deleted": l2_deleted,
        "message": "Cache entry deleted"
    }

@app.post("/cache/invalidate")
async def invalidate_cache(pattern: str, cache_levels: List[CacheLevel] = None):
    """Invalidate cache entries by pattern"""
    await cache_manager.invalidate(pattern, cache_levels)
    return {"pattern": pattern, "cache_levels": cache_levels, "message": "Cache invalidated"}

@app.get("/cache/stats")
async def get_cache_stats():
    """Get cache statistics"""
    return cache_manager.get_combined_stats()

@app.post("/cache/strategy")
async def set_cache_strategy(strategy: CacheStrategy):
    """Set caching strategy"""
    cache_manager.set_strategy(strategy)
    return {"strategy": strategy.value, "message": "Cache strategy updated"}

@app.post("/cdn/configure")
async def configure_cdn(name: str, config: CDNConfig):
    """Configure CDN provider"""
    cache_manager.cdn_manager.configure_cdn(name, config)
    return {"name": name, "provider": config.provider.value, "message": "CDN configured"}

@app.post("/cdn/invalidate")
async def invalidate_cdn(pattern: str, cache_levels: List[CacheLevel], reason: str):
    """Invalidate CDN cache"""
    success = await cache_manager.cdn_manager.invalidate(pattern, cache_levels, reason)
    return {"pattern": pattern, "success": success, "message": "CDN invalidation queued"}

# Demo endpoints
@app.post("/demo/cache-performance")
async def demo_cache_performance():
    """Demonstrate cache performance"""
    
    # Clear caches
    cache_manager.l1_cache.clear()
    cache_manager.l2_cache.cache.clear()
    
    # Test data
    test_data = {f"key_{i}": f"value_{i}" for i in range(100)}
    
    # Warm up caches
    for key, value in test_data.items():
        await cache_manager.set(key, value, 300)
    
    # Test cache hits
    hit_times = []
    for key in test_data.keys():
        start_time = datetime.now()
        await cache_manager.get(key)
        hit_time = (datetime.now() - start_time).total_seconds()
        hit_times.append(hit_time)
    
    # Test cache misses
    miss_times = []
    for i in range(100, 150):
        key = f"nonexistent_{i}"
        start_time = datetime.now()
        await cache_manager.get(key)
        miss_time = (datetime.now() - start_time).total_seconds()
        miss_times.append(miss_time)
    
    stats = cache_manager.get_combined_stats()
    
    return {
        "message": "Cache performance test completed",
        "test_results": {
            "cache_entries": len(test_data),
            "cache_hits": len(hit_times),
            "cache_misses": len(miss_times),
            "avg_hit_time": sum(hit_times) / len(hit_times) if hit_times else 0,
            "avg_miss_time": sum(miss_times) / len(miss_times) if miss_times else 0,
            "speedup_ratio": (sum(miss_times) / sum(hit_times)) if hit_times and miss_times else 0
        },
        "cache_stats": stats
    }

@app.post("/demo/strategies-comparison")
async def compare_cache_strategies():
    """Compare different caching strategies"""
    
    results = {}
    test_data = {f"strategy_key_{i}": f"strategy_value_{i}" for i in range(50)}
    
    for strategy in CacheStrategy:
        # Set strategy
        cache_manager.set_strategy(strategy)
        
        # Clear caches
        cache_manager.l1_cache.clear()
        cache_manager.l2_cache.cache.clear()
        
        # Test strategy
        start_time = datetime.now()
        
        # Write operations
        for key, value in test_data.items():
            await cache_manager.set(key, value, 300)
        
        # Read operations
        for key in test_data.keys():
            await cache_manager.get(key)
        
        total_time = (datetime.now() - start_time).total_seconds()
        stats = cache_manager.get_combined_stats()
        
        results[strategy.value] = {
            "total_time": total_time,
            "hit_rate": stats["combined"]["overall_hit_rate"],
            "memory_usage": stats["combined"]["total_memory_usage"]
        }
    
    return {
        "message": "Cache strategies comparison completed",
        "results": results,
        "best_strategy": min(results.keys(), key=lambda k: results[k]["total_time"])
    }

@app.post("/demo/cdn-integration")
async def demo_cdn_integration():
    """Demonstrate CDN integration"""
    
    # Configure CDN
    cdn_config = CDNConfig(
        provider=CDNProvider.CLOUDFLARE,
        domain="cdn.example.com",
        cache_ttl=3600,
        compression=True,
        https=True,
        custom_headers={"X-Cache-Status": "HIT"}
    )
    
    cache_manager.cdn_manager.configure_cdn("main", cdn_config)
    
    # Add cache rules
    cache_manager.cdn_manager.add_cache_rule("/static/", 86400, CacheLevel.L3)  # 24 hours
    cache_manager.cdn_manager.add_cache_rule("/api/", 300, CacheLevel.L2)  # 5 minutes
    cache_manager.cdn_manager.add_cache_rule("/images/", 7200, CacheLevel.L3)  # 2 hours
    
    # Test cache rules
    test_paths = [
        "/static/css/main.css",
        "/api/users",
        "/images/logo.png",
        "/dynamic/content"
    ]
    
    rules_applied = {}
    for path in test_paths:
        rule = cache_manager.cdn_manager.get_cache_rule(path)
        rules_applied[path] = rule if rule else {"ttl": 0, "cache_level": "none"}
    
    # Test CDN invalidation
    await cache_manager.cdn_manager.invalidate("/static/*", [CacheLevel.L3], "Content update")
    
    return {
        "message": "CDN integration demo completed",
        "cdn_config": {
            "provider": cdn_config.provider.value,
            "domain": cdn_config.domain,
            "cache_ttl": cdn_config.cache_ttl
        },
        "cache_rules": rules_applied,
        "invalidation_queue_size": len(cache_manager.cdn_manager.invalidation_queue)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Distributed Caching & CDN Integration",
        "cache_levels": [level.value for level in CacheLevel],
        "cache_strategies": [strategy.value for strategy in CacheStrategy],
        "cdn_providers": [provider.value for provider in CDNProvider],
        "endpoints": {
            "cache": {
                "get": "GET /cache/{key}",
                "set": "POST /cache/{key}",
                "delete": "DELETE /cache/{key}",
                "invalidate": "POST /cache/invalidate",
                "stats": "GET /cache/stats",
                "strategy": "POST /cache/strategy"
            },
            "cdn": {
                "configure": "POST /cdn/configure",
                "invalidate": "POST /cdn/invalidate"
            }
        },
        "demo": {
            "performance": "/demo/cache-performance",
            "strategies": "/demo/strategies-comparison",
            "cdn": "/demo/cdn-integration"
        },
        "features": [
            "Multi-level caching (L1, L2, L3)",
            "Cache-aside pattern",
            "Read-through pattern",
            "Write-through pattern",
            "Write-behind pattern",
            "CDN integration",
            "Cache invalidation",
            "Performance monitoring"
        ],
        "cache_hierarchy": {
            "l1": "Memory cache (fastest, smallest)",
            "l2": "Redis cache (fast, medium size)",
            "l3": "CDN cache (slowest, largest)",
            "database": "Persistent storage (slowest, unlimited)"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
