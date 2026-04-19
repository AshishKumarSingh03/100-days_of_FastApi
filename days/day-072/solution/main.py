"""
Day 072 Solution: Advanced API Distributed Caching
Demonstrates sophisticated distributed caching patterns and CDN integration.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Distributed Caching",
    description="Sophisticated distributed caching patterns and CDN integration demonstration",
    version="1.0.0"
)

# Enums
class CacheType(str, Enum):
    REDIS = "redis"
    MEMCACHED = "memcached"
    IN_MEMORY = "in_memory"
    HAZELCAST = "hazelcast"
    COHERENCE = "coherence"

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

class CDNProvider(str, Enum):
    CLOUDFLARE = "cloudflare"
    AKAMAI = "akamai"
    FASTLY = "fastly"
    AWS_CLOUDFRONT = "aws_cloudfront"
    AZURE_CDN = "azure_cdn"

# Models
class CacheEntry(BaseModel):
    key: str
    value: Any
    ttl_seconds: int
    created_at: datetime = Field(default_factory=datetime.now)
    last_accessed: datetime = Field(default_factory=datetime.now)
    access_count: int = 0
    size_bytes: int = 0
    tags: List[str] = []

class CacheNode(BaseModel):
    id: str
    host: str
    port: int
    cache_type: CacheType
    max_memory_mb: int
    current_memory_mb: int = 0
    hit_rate: float = 0.0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class CacheCluster(BaseModel):
    id: str
    name: str
    nodes: List[str]  # Node IDs
    replication_factor: int = 1
    consistency_level: str = "eventual"
    created_at: datetime = Field(default_factory=datetime.now)

class CDNConfiguration(BaseModel):
    id: str
    provider: CDNProvider
    distribution_domain: str
    origin_servers: List[str]
    cache_ttl_seconds: int
    cache_rules: List[Dict[str, Any]] = []
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class CacheMetrics(BaseModel):
    node_id: str
    total_requests: int
    cache_hits: int
    cache_misses: int
    hit_rate: float
    evictions: int
    memory_usage_mb: float
    timestamp: datetime = Field(default_factory=datetime.now)

# Distributed Cache Manager
class DistributedCacheManager:
    def __init__(self):
        self.cache_entries = {}
        self.cache_nodes = {}
        self.cache_clusters = {}
        self.cdn_configs = {}
        self.metrics = {}
        self.next_node_id = 1
        self.next_cluster_id = 1
        self.next_cdn_id = 1
        self.next_metric_id = 1
        
        # Initialize default cache nodes
        self._initialize_default_nodes()
    
    def _initialize_default_nodes(self):
        """Initialize default cache nodes"""
        default_nodes = [
            {"host": "redis-1", "port": 6379, "cache_type": CacheType.REDIS, "max_memory_mb": 1024},
            {"host": "redis-2", "port": 6379, "cache_type": CacheType.REDIS, "max_memory_mb": 1024},
            {"host": "memcached-1", "port": 11211, "cache_type": CacheType.MEMCACHED, "max_memory_mb": 512},
        ]
        
        for node_config in default_nodes:
            self.create_cache_node(**node_config)
    
    def create_cache_node(self, host: str, port: int, cache_type: CacheType,
                        max_memory_mb: int) -> str:
        """Create a cache node"""
        node_id = f"node_{self.next_node_id:06d}"
        self.next_node_id += 1
        
        node = CacheNode(
            id=node_id,
            host=host,
            port=port,
            cache_type=cache_type,
            max_memory_mb=max_memory_mb
        )
        
        self.cache_nodes[node_id] = node
        return node_id
    
    def create_cache_cluster(self, name: str, node_ids: List[str],
                           replication_factor: int = 1,
                           consistency_level: str = "eventual") -> str:
        """Create a cache cluster"""
        cluster_id = f"cluster_{self.next_cluster_id:06d}"
        self.next_cluster_id += 1
        
        cluster = CacheCluster(
            id=cluster_id,
            name=name,
            nodes=node_ids,
            replication_factor=replication_factor,
            consistency_level=consistency_level
        )
        
        self.cache_clusters[cluster_id] = cluster
        return cluster_id
    
    def create_cdn_config(self, provider: CDNProvider, distribution_domain: str,
                        origin_servers: List[str], cache_ttl_seconds: int,
                        cache_rules: List[Dict[str, Any]] = None) -> str:
        """Create CDN configuration"""
        cdn_id = f"cdn_{self.next_cdn_id:06d}"
        self.next_cdn_id += 1
        
        cdn_config = CDNConfiguration(
            id=cdn_id,
            provider=provider,
            distribution_domain=distribution_domain,
            origin_servers=origin_servers,
            cache_ttl_seconds=cache_ttl_seconds,
            cache_rules=cache_rules or []
        )
        
        self.cdn_configs[cdn_id] = cdn_config
        return cdn_id
    
    async def get(self, key: str, node_id: str = None, strategy: CacheStrategy = CacheStrategy.CACHE_ASIDE) -> Optional[Any]:
        """Get value from cache"""
        target_node_id = node_id
        
        # Select node if not specified
        if not target_node_id:
            target_node_id = self._select_node_for_key(key)
        
        node = self.cache_nodes.get(target_node_id)
        if not node or not node.is_active:
            return None
        
        # Simulate cache lookup
        entry = self.cache_entries.get(f"{target_node_id}:{key}")
        
        if entry:
            # Check TTL
            if self._is_expired(entry):
                del self.cache_entries[f"{target_node_id}:{key}"]
                await self._record_miss(target_node_id)
                return None
            
            # Update access info
            entry.last_accessed = datetime.now()
            entry.access_count += 1
            
            await self._record_hit(target_node_id)
            return entry.value
        else:
            await self._record_miss(target_node_id)
            return None
    
    async def set(self, key: str, value: Any, ttl_seconds: int = 3600,
                 node_id: str = None, tags: List[str] = None,
                 strategy: CacheStrategy = CacheStrategy.CACHE_ASIDE) -> bool:
        """Set value in cache"""
        target_node_id = node_id
        
        # Select node if not specified
        if not target_node_id:
            target_node_id = self._select_node_for_key(key)
        
        node = self.cache_nodes.get(target_node_id)
        if not node or not node.is_active:
            return False
        
        # Calculate size (simplified)
        value_size = len(str(value).encode('utf-8'))
        
        # Check memory limit
        if node.current_memory_mb + (value_size / 1024 / 1024) > node.max_memory_mb:
            await self._evict_lru_entries(target_node_id)
        
        # Create cache entry
        entry = CacheEntry(
            key=key,
            value=value,
            ttl_seconds=ttl_seconds,
            size_bytes=value_size,
            tags=tags or []
        )
        
        self.cache_entries[f"{target_node_id}:{key}"] = entry
        node.current_memory_mb += value_size / 1024 / 1024
        
        # Replicate if needed
        await self._replicate_entry(key, value, ttl_seconds, target_node_id)
        
        return True
    
    async def delete(self, key: str, node_id: str = None) -> bool:
        """Delete value from cache"""
        target_node_id = node_id or self._select_node_for_key(key)
        
        entry_key = f"{target_node_id}:{key}"
        if entry_key in self.cache_entries:
            entry = self.cache_entries[entry_key]
            node = self.cache_nodes.get(target_node_id)
            
            if node:
                node.current_memory_mb -= entry.size_bytes / 1024 / 1024
            
            del self.cache_entries[entry_key]
            await self._invalidate_replicas(key, target_node_id)
            return True
        
        return False
    
    async def invalidate_by_tags(self, tags: List[str]) -> int:
        """Invalidate entries by tags"""
        invalidated_count = 0
        
        for entry_key, entry in list(self.cache_entries.items()):
            if any(tag in entry.tags for tag in tags):
                node_id = entry_key.split(":")[0]
                node = self.cache_nodes.get(node_id)
                
                if node:
                    node.current_memory_mb -= entry.size_bytes / 1024 / 1024
                
                del self.cache_entries[entry_key]
                invalidated_count += 1
        
        return invalidated_count
    
    def _select_node_for_key(self, key: str) -> str:
        """Select cache node for key using consistent hashing"""
        if not self.cache_nodes:
            return "default"
        
        # Simple hash-based selection
        active_nodes = [node_id for node_id, node in self.cache_nodes.items() if node.is_active]
        
        if not active_nodes:
            return "default"
        
        hash_value = hash(key) % len(active_nodes)
        return active_nodes[hash_value]
    
    def _is_expired(self, entry: CacheEntry) -> bool:
        """Check if cache entry is expired"""
        return datetime.now() > entry.created_at + timedelta(seconds=entry.ttl_seconds)
    
    async def _evict_lru_entries(self, node_id: str):
        """Evict LRU entries to free memory"""
        node_entries = {
            k: v for k, v in self.cache_entries.items()
            if k.startswith(f"{node_id}:")
        }
        
        # Sort by last accessed time
        sorted_entries = sorted(
            node_entries.items(),
            key=lambda x: x[1].last_accessed
        )
        
        # Evict oldest entries
        evicted_count = 0
        for entry_key, entry in sorted_entries:
            if evicted_count >= 10:  # Evict up to 10 entries
                break
            
            node = self.cache_nodes.get(node_id)
            if node:
                node.current_memory_mb -= entry.size_bytes / 1024 / 1024
            
            del self.cache_entries[entry_key]
            evicted_count += 1
    
    async def _replicate_entry(self, key: str, value: Any, ttl_seconds: int, source_node_id: str):
        """Replicate entry to other nodes"""
        # Find cluster for source node
        cluster = None
        for clust in self.cache_clusters.values():
            if source_node_id in clust.nodes:
                cluster = clust
                break
        
        if not cluster or cluster.replication_factor <= 1:
            return
        
        # Replicate to additional nodes
        replication_nodes = [
            node_id for node_id in cluster.nodes
            if node_id != source_node_id
        ][:cluster.replication_factor - 1]
        
        for node_id in replication_nodes:
            entry_key = f"{node_id}:{key}"
            if entry_key not in self.cache_entries:
                entry = CacheEntry(
                    key=key,
                    value=value,
                    ttl_seconds=ttl_seconds,
                    size_bytes=len(str(value).encode('utf-8'))
                )
                self.cache_entries[entry_key] = entry
    
    async def _invalidate_replicas(self, key: str, source_node_id: str):
        """Invalidate replicated entries"""
        # Find cluster for source node
        cluster = None
        for clust in self.cache_clusters.values():
            if source_node_id in clust.nodes:
                cluster = clust
                break
        
        if not cluster:
            return
        
        # Invalidate from all nodes in cluster
        for node_id in cluster.nodes:
            entry_key = f"{node_id}:{key}"
            if entry_key in self.cache_entries:
                entry = self.cache_entries[entry_key]
                node = self.cache_nodes.get(node_id)
                
                if node:
                    node.current_memory_mb -= entry.size_bytes / 1024 / 1024
                
                del self.cache_entries[entry_key]
    
    async def _record_hit(self, node_id: str):
        """Record cache hit"""
        self._update_metrics(node_id, hit=True)
    
    async def _record_miss(self, node_id: str):
        """Record cache miss"""
        self._update_metrics(node_id, hit=False)
    
    def _update_metrics(self, node_id: str, hit: bool):
        """Update cache metrics"""
        if node_id not in self.metrics:
            self.metrics[node_id] = {
                "total_requests": 0,
                "cache_hits": 0,
                "cache_misses": 0,
                "hit_rate": 0.0,
                "evictions": 0
            }
        
        metrics = self.metrics[node_id]
        metrics["total_requests"] += 1
        
        if hit:
            metrics["cache_hits"] += 1
        else:
            metrics["cache_misses"] += 1
        
        metrics["hit_rate"] = metrics["cache_hits"] / metrics["total_requests"] if metrics["total_requests"] > 0 else 0
        
        # Update node hit rate
        node = self.cache_nodes.get(node_id)
        if node:
            node.hit_rate = metrics["hit_rate"]
    
    def get_cache_statistics(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics"""
        total_entries = len(self.cache_entries)
        total_memory_mb = sum(node.current_memory_mb for node in self.cache_nodes.values())
        max_memory_mb = sum(node.max_memory_mb for node in self.cache_nodes.values())
        
        # Calculate global hit rate
        total_requests = sum(m["total_requests"] for m in self.metrics.values())
        total_hits = sum(m["cache_hits"] for m in self.metrics.values())
        global_hit_rate = total_hits / total_requests if total_requests > 0 else 0
        
        # Node statistics
        node_stats = []
        for node in self.cache_nodes.values():
            node_metrics = self.metrics.get(node.id, {})
            node_stats.append({
                "node_id": node.id,
                "host": node.host,
                "cache_type": node.cache_type.value,
                "memory_usage_mb": node.current_memory_mb,
                "max_memory_mb": node.max_memory_mb,
                "memory_utilization": node.current_memory_mb / node.max_memory_mb if node.max_memory_mb > 0 else 0,
                "hit_rate": node.hit_rate,
                "is_active": node.is_active
            })
        
        return {
            "total_entries": total_entries,
            "total_memory_mb": total_memory_mb,
            "max_memory_mb": max_memory_mb,
            "memory_utilization": total_memory_mb / max_memory_mb if max_memory_mb > 0 else 0,
            "global_hit_rate": global_hit_rate,
            "total_requests": total_requests,
            "total_hits": total_hits,
            "total_misses": total_requests - total_hits,
            "active_nodes": len([n for n in self.cache_nodes.values() if n.is_active]),
            "total_nodes": len(self.cache_nodes),
            "node_statistics": node_stats
        }
    
    async def warm_up_cache(self, data: Dict[str, Any], ttl_seconds: int = 3600) -> int:
        """Warm up cache with initial data"""
        warmed_count = 0
        
        for key, value in data.items():
            success = await self.set(key, value, ttl_seconds)
            if success:
                warmed_count += 1
        
        return warmed_count

# Initialize distributed cache manager
cache_manager = DistributedCacheManager()

# Create cache cluster
cluster_node_ids = list(cache_manager.cache_nodes.keys())[:2]
cache_manager.create_cache_cluster(
    "primary_cluster",
    cluster_node_ids,
    replication_factor=2,
    consistency_level="eventual"
)

# Create CDN configuration
cache_manager.create_cdn_config(
    CDNProvider.CLOUDFLARE,
    "cdn.example.com",
    ["origin1.example.com", "origin2.example.com"],
    cache_ttl_seconds=3600,
    cache_rules=[
        {"pattern": "*.js", "ttl": 86400},
        {"pattern": "*.css", "ttl": 86400},
        {"pattern": "*.png", "ttl": 604800}
    ]
)

# API Endpoints
@app.post("/cache/nodes")
async def create_cache_node(host: str, port: int, cache_type: CacheType,
                        max_memory_mb: int):
    """Create a cache node"""
    node_id = cache_manager.create_cache_node(host, port, cache_type, max_memory_mb)
    return {"node_id": node_id, "message": "Cache node created successfully"}

@app.get("/cache/nodes")
async def list_cache_nodes():
    """List all cache nodes"""
    return {"nodes": [node.dict() for node in cache_manager.cache_nodes.values()]}

@app.post("/cache/clusters")
async def create_cache_cluster(name: str, node_ids: List[str],
                           replication_factor: int = 1,
                           consistency_level: str = "eventual"):
    """Create a cache cluster"""
    cluster_id = cache_manager.create_cache_cluster(name, node_ids, replication_factor, consistency_level)
    return {"cluster_id": cluster_id, "message": "Cache cluster created successfully"}

@app.get("/cache/clusters")
async def list_cache_clusters():
    """List all cache clusters"""
    return {"clusters": [cluster.dict() for cluster in cache_manager.cache_clusters.values()]}

@app.post("/cache/cdn-configs")
async def create_cdn_config(provider: CDNProvider, distribution_domain: str,
                        origin_servers: List[str], cache_ttl_seconds: int,
                        cache_rules: List[Dict[str, Any]] = None):
    """Create CDN configuration"""
    cdn_id = cache_manager.create_cdn_config(provider, distribution_domain, origin_servers, cache_ttl_seconds, cache_rules)
    return {"cdn_id": cdn_id, "message": "CDN configuration created successfully"}

@app.get("/cache/cdn-configs")
async def list_cdn_configs():
    """List all CDN configurations"""
    return {"cdn_configs": [cdn.dict() for cdn in cache_manager.cdn_configs.values()]}

@app.get("/cache/{key}")
async def get_cache_value(key: str, node_id: str = None, strategy: CacheStrategy = CacheStrategy.CACHE_ASIDE):
    """Get value from cache"""
    value = await cache_manager.get(key, node_id, strategy)
    return {"key": key, "value": value, "found": value is not None}

@app.post("/cache/{key}")
async def set_cache_value(key: str, value: Any, ttl_seconds: int = 3600,
                     node_id: str = None, tags: List[str] = None,
                     strategy: CacheStrategy = CacheStrategy.CACHE_ASIDE):
    """Set value in cache"""
    success = await cache_manager.set(key, value, ttl_seconds, node_id, tags, strategy)
    return {"key": key, "success": success, "message": "Value cached successfully" if success else "Failed to cache value"}

@app.delete("/cache/{key}")
async def delete_cache_value(key: str, node_id: str = None):
    """Delete value from cache"""
    success = await cache_manager.delete(key, node_id)
    return {"key": key, "success": success, "message": "Value deleted successfully" if success else "Value not found"}

@app.post("/cache/invalidate-by-tags")
async def invalidate_by_tags(tags: List[str]):
    """Invalidate cache entries by tags"""
    invalidated_count = await cache_manager.invalidate_by_tags(tags)
    return {"invalidated_count": invalidated_count, "message": f"Invalidated {invalidated_count} entries"}

@app.post("/cache/warm-up")
async def warm_up_cache(data: Dict[str, Any], ttl_seconds: int = 3600):
    """Warm up cache with initial data"""
    warmed_count = await cache_manager.warm_up_cache(data, ttl_seconds)
    return {"warmed_count": warmed_count, "message": f"Warmed up {warmed_count} cache entries"}

@app.get("/cache/statistics")
async def get_cache_statistics():
    """Get comprehensive cache statistics"""
    return cache_manager.get_cache_statistics()

# Demo endpoints
@app.post("/demo/cache-performance")
async def cache_performance_demo():
    """Demonstrate cache performance"""
    
    # Test data
    test_data = {
        f"key_{i}": f"value_{i}" for i in range(100)
    }
    
    # Warm up cache
    warmed_count = await cache_manager.warm_up_cache(test_data, ttl_seconds=300)
    
    # Test cache hits
    hit_results = []
    for i in range(50):
        key = f"key_{i}"
        start_time = datetime.now()
        value = await cache_manager.get(key)
        end_time = datetime.now()
        
        hit_results.append({
            "key": key,
            "found": value is not None,
            "response_time_ms": (end_time - start_time).total_seconds() * 1000
        })
    
    # Test cache misses
    miss_results = []
    for i in range(100, 120):
        key = f"key_{i}"
        start_time = datetime.now()
        value = await cache_manager.get(key)
        end_time = datetime.now()
        
        miss_results.append({
            "key": key,
            "found": value is not None,
            "response_time_ms": (end_time - start_time).total_seconds() * 1000
        })
    
    stats = cache_manager.get_cache_statistics()
    
    return {
        "message": "Cache performance demonstration completed",
        "warm_up_results": {"warmed_entries": warmed_count},
        "cache_hit_tests": {
            "total_tests": len(hit_results),
            "hits": len([r for r in hit_results if r["found"]]),
            "average_response_time_ms": sum(r["response_time_ms"] for r in hit_results) / len(hit_results)
        },
        "cache_miss_tests": {
            "total_tests": len(miss_results),
            "misses": len([r for r in miss_results if not r["found"]]),
            "average_response_time_ms": sum(r["response_time_ms"] for r in miss_results) / len(miss_results)
        },
        "cache_statistics": stats
    }

@app.post("/demo/distributed-caching")
async def distributed_caching_demo():
    """Demonstrate distributed caching patterns"""
    
    # Create test data with different tags
    tagged_data = {
        "user:123": {"name": "John Doe", "email": "john@example.com"},
        "user:456": {"name": "Jane Smith", "email": "jane@example.com"},
        "product:789": {"name": "Laptop", "price": 999.99},
        "product:101": {"name": "Mouse", "price": 29.99}
    }
    
    # Cache with tags
    cached_items = []
    for key, value in tagged_data.items():
        tags = ["user"] if "user" in key else ["product"]
        success = await cache_manager.set(key, value, ttl_seconds=600, tags=tags)
        cached_items.append({"key": key, "success": success, "tags": tags})
    
    # Test replication
    replication_results = []
    for key in tagged_data.keys():
        # Get from different nodes
        value1 = await cache_manager.get(key, "node_000001")
        value2 = await cache_manager.get(key, "node_000002")
        
        replication_results.append({
            "key": key,
            "node1_found": value1 is not None,
            "node2_found": value2 is not None,
            "replicated": value1 is not None and value2 is not None
        })
    
    # Invalidate by tags
    invalidated_count = await cache_manager.invalidate_by_tags(["user"])
    
    return {
        "message": "Distributed caching demonstration completed",
        "cached_items": cached_items,
        "replication_results": replication_results,
        "invalidation_results": {"invalidated_user_entries": invalidated_count},
        "cache_statistics": cache_manager.get_cache_statistics()
    }

@app.post("/demo/cdn-integration")
async def cdn_integration_demo():
    """Demonstrate CDN integration patterns"""
    
    # Simulate CDN cache behavior
    cdn_scenarios = [
        {
            "resource": "/static/js/app.js",
            "cache_ttl": 86400,
            "hits": 1000,
            "misses": 10
        },
        {
            "resource": "/static/css/styles.css",
            "cache_ttl": 86400,
            "hits": 800,
            "misses": 5
        },
        {
            "resource": "/api/users",
            "cache_ttl": 300,
            "hits": 200,
            "misses": 50
        }
    ]
    
    cdn_results = []
    for scenario in cdn_scenarios:
        hit_rate = scenario["hits"] / (scenario["hits"] + scenario["misses"])
        
        cdn_results.append({
            "resource": scenario["resource"],
            "cache_ttl_seconds": scenario["cache_ttl"],
            "total_requests": scenario["hits"] + scenario["misses"],
            "cache_hits": scenario["hits"],
            "cache_misses": scenario["misses"],
            "hit_rate": hit_rate,
            "bandwidth_saved_gb": (scenario["hits"] * 0.1) / 1024  # Simulated bandwidth saving
        })
    
    return {
        "message": "CDN integration demonstration completed",
        "cdn_configurations": [cdn.dict() for cdn in cache_manager.cdn_configs.values()],
        "cdn_performance": cdn_results,
        "total_bandwidth_saved_gb": sum(r["bandwidth_saved_gb"] for r in cdn_results)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Distributed Caching",
        "cache_types": [t.value for t in CacheType],
        "cache_strategies": [s.value for s in CacheStrategy],
        "eviction_policies": [p.value for p in EvictionPolicy],
        "cdn_providers": [p.value for p in CDNProvider],
        "endpoints": {
            "nodes": {
                "create": "POST /cache/nodes",
                "list": "GET /cache/nodes"
            },
            "clusters": {
                "create": "POST /cache/clusters",
                "list": "GET /cache/clusters"
            },
            "cdn": {
                "create_config": "POST /cache/cdn-configs",
                "list_configs": "GET /cache/cdn-configs"
            },
            "operations": {
                "get": "GET /cache/{key}",
                "set": "POST /cache/{key}",
                "delete": "DELETE /cache/{key}",
                "invalidate_tags": "POST /cache/invalidate-by-tags",
                "warm_up": "POST /cache/warm-up"
            },
            "statistics": "GET /cache/statistics"
        },
        "demo": {
            "cache_performance": "/demo/cache-performance",
            "distributed_caching": "/demo/distributed-caching",
            "cdn_integration": "/demo/cdn-integration"
        },
        "features": [
            "Multiple cache node types",
            "Distributed cache clusters",
            "Replication and consistency",
            "CDN integration",
            "Cache invalidation strategies",
            "Performance monitoring",
            "Cache warming",
            "Tag-based invalidation"
        ],
        "caching_patterns": {
            "cache_aside": "Application manages cache explicitly",
            "read_through": "Cache manages reads automatically",
            "write_through": "Cache manages writes automatically",
            "write_behind": "Async write to cache",
            "refresh_ahead": "Proactive cache refresh"
        },
        "distributed_features": {
            "consistent_hashing": "Even key distribution",
            "replication": "Data redundancy",
            "failover": "High availability",
            "sharding": "Horizontal scaling",
            "consistency_levels": "Eventual vs strong consistency"
        },
        "cdn_integration": {
            "static_assets": "Long-term caching",
            "api_responses": "Short-term caching",
            "cache_rules": "Flexible caching policies",
            "edge_locations": "Global distribution",
            "bandwidth_optimization": "Reduced origin load"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
