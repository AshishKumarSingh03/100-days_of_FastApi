"""
Example 2: Connection Pooling Configuration
Demonstrates different connection pooling strategies and configurations.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import asyncio

app = FastAPI(title="Connection Pooling Configuration")

# Models
class PoolConfig(BaseModel):
    pool_size: int = 10
    max_overflow: int = 20
    pool_timeout: int = 30
    pool_recycle: int = 1800
    pool_pre_ping: bool = True

class PoolStats(BaseModel):
    active_connections: int
    idle_connections: int
    total_requests: int
    failed_requests: int
    average_wait_time_ms: float
    pool_utilization: float

class ConnectionInfo(BaseModel):
    connection_id: str
    created_at: datetime
    last_used: datetime
    is_active: bool
    query_count: int

# Mock connection pool systems
class ConnectionPoolManager:
    def __init__(self, config: PoolConfig):
        self.config = config
        self.connections: Dict[str, ConnectionInfo] = {}
        self.active_connections = 0
        self.total_requests = 0
        self.failed_requests = 0
        self.wait_times = []
        self.next_connection_id = 1
    
    async def get_connection(self) -> str:
        """Get connection from pool"""
        self.total_requests += 1
        start_time = datetime.now()
        
        # Check if pool is available
        if self.active_connections >= self.config.pool_size + self.config.pool_overflow:
            self.failed_requests += 1
            raise HTTPException(status_code=503, detail="Connection pool exhausted")
        
        # Create new connection
        connection_id = f"conn_{self.next_connection_id:04d}"
        self.next_connection_id += 1
        
        connection_info = ConnectionInfo(
            connection_id=connection_id,
            created_at=datetime.now(),
            last_used=datetime.now(),
            is_active=True,
            query_count=0
        )
        
        self.connections[connection_id] = connection_info
        self.active_connections += 1
        
        # Record wait time
        wait_time = (datetime.now() - start_time).total_seconds() * 1000
        self.wait_times.append(wait_time)
        
        return connection_id
    
    async def release_connection(self, connection_id: str):
        """Release connection back to pool"""
        if connection_id in self.connections:
            self.connections[connection_id].is_active = False
            self.active_connections -= 1
    
    async def execute_with_connection(self, query: str) -> Dict[str, Any]:
        """Execute query using connection from pool"""
        connection = None
        try:
            connection = await self.get_connection()
            
            # Simulate query execution
            await asyncio.sleep(0.01)
            
            # Update connection usage
            if connection in self.connections:
                self.connections[connection].query_count += 1
                self.connections[connection].last_used = datetime.now()
            
            return {
                "query": query,
                "connection_id": connection,
                "executed_at": datetime.now()
            }
        
        finally:
            if connection:
                await self.release_connection(connection)
    
    def get_pool_stats(self) -> PoolStats:
        """Get pool statistics"""
        active = sum(1 for conn in self.connections.values() if conn.is_active)
        idle = len(self.connections) - active
        
        avg_wait = sum(self.wait_times) / len(self.wait_times) if self.wait_times else 0
        utilization = active / self.config.pool_size if self.config.pool_size > 0 else 0
        
        return PoolStats(
            active_connections=active,
            idle_connections=idle,
            total_requests=self.total_requests,
            failed_requests=self.failed_requests,
            average_wait_time_ms=avg_wait,
            pool_utilization=utilization
        )
    
    def get_connection_details(self) -> List[ConnectionInfo]:
        """Get detailed connection information"""
        return list(self.connections.values())

# Multiple pool configurations
class PoolManager:
    def __init__(self):
        self.pools = {
            "default": ConnectionPoolManager(PoolConfig()),
            "high_concurrency": ConnectionPoolManager(PoolConfig(
                pool_size=20,
                max_overflow=40,
                pool_timeout=10
            )),
            "low_latency": ConnectionPoolManager(PoolConfig(
                pool_size=50,
                max_overflow=100,
                pool_timeout=5,
                pool_pre_ping=True
            )),
            "resource_constrained": ConnectionPoolManager(PoolConfig(
                pool_size=5,
                max_overflow=10,
                pool_timeout=60
            ))
        }
    
    def get_pool(self, pool_name: str) -> ConnectionPoolManager:
        """Get specific pool"""
        if pool_name not in self.pools:
            raise HTTPException(status_code=404, detail=f"Pool {pool_name} not found")
        return self.pools[pool_name]
    
    def list_pools(self) -> Dict[str, PoolConfig]:
        """List all pool configurations"""
        return {name: pool.config for name, pool in self.pools.items()}

# Initialize pool manager
pool_manager = PoolManager()

# Endpoints
@app.get("/pools")
async def list_pools():
    """List all connection pools"""
    pools = pool_manager.list_pools()
    return {
        "pools": pools,
        "total_pools": len(pools)
    }

@app.get("/pools/{pool_name}/stats", response_model=PoolStats)
async def get_pool_stats(pool_name: str):
    """Get pool statistics"""
    pool = pool_manager.get_pool(pool_name)
    return pool.get_pool_stats()

@app.get("/pools/{pool_name}/connections")
async def get_pool_connections(pool_name: str):
    """Get detailed connection information"""
    pool = pool_manager.get_pool(pool_name)
    return {
        "pool_name": pool_name,
        "connections": pool.get_connection_details(),
        "total_connections": len(pool.connections)
    }

@app.post("/pools/{pool_name}/execute")
async def execute_query(pool_name: str, query: str):
    """Execute query using specific pool"""
    pool = pool_manager.get_pool(pool_name)
    result = await pool.execute_with_connection(query)
    
    stats = pool.get_pool_stats()
    
    return {
        "result": result,
        "pool_stats": stats.model_dump()
    }

@app.post("/pools/{pool_name}/load-test")
async def load_test_pool(pool_name: str, concurrent_queries: int = 10):
    """Load test specific pool"""
    pool = pool_manager.get_pool(pool_name)
    
    start_time = datetime.now()
    
    # Execute concurrent queries
    tasks = []
    for i in range(concurrent_queries):
        task = pool.execute_with_connection(f"SELECT * FROM test_table WHERE id = {i}")
        tasks.append(task)
    
    results = await asyncio.gather(*tasks)
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds() * 1000
    
    stats = pool.get_pool_stats()
    
    return {
        "load_test": {
            "pool_name": pool_name,
            "concurrent_queries": concurrent_queries,
            "duration_ms": duration,
            "queries_per_second": (concurrent_queries / duration) * 1000,
            "successful_queries": len(results)
        },
        "pool_stats": stats.model_dump()
    }

@app.post("/pools/{pool_name}/reset")
async def reset_pool(pool_name: str):
    """Reset pool statistics"""
    pool = pool_manager.get_pool(pool_name)
    
    # Clear connections and stats
    pool.connections.clear()
    pool.active_connections = 0
    pool.total_requests = 0
    pool.failed_requests = 0
    pool.wait_times.clear()
    pool.next_connection_id = 1
    
    return {"message": f"Pool {pool_name} reset successfully"}

# Comparison endpoints
@app.get("/pools/comparison")
async def compare_pools():
    """Compare all pool configurations and stats"""
    comparison = {}
    
    for pool_name, pool in pool_manager.pools.items():
        stats = pool.get_pool_stats()
        comparison[pool_name] = {
            "config": pool.config.model_dump(),
            "stats": stats.model_dump()
        }
    
    return comparison

@app.post("/demo/load-test-all")
async def load_test_all_pools(concurrent_queries: int = 20):
    """Load test all pools simultaneously"""
    tasks = []
    
    for pool_name in pool_manager.pools.keys():
        task = load_test_pool(pool_name, concurrent_queries // len(pool_manager.pools))
        tasks.append(task)
    
    results = await asyncio.gather(*tasks)
    
    return {
        "message": "Load test completed for all pools",
        "results": results,
        "summary": {
            "total_pools": len(results),
            "total_queries": sum(r["load_test"]["successful_queries"] for r in results)
        }
    }

@app.post("/demo/create-connections")
async def create_demo_connections(pool_name: str = "default", count: int = 50):
    """Create demo connections to test pool behavior"""
    pool = pool_manager.get_pool(pool_name)
    
    created_connections = []
    for i in range(count):
        try:
            connection = await pool.get_connection()
            created_connections.append(connection)
        except HTTPException:
            break  # Pool exhausted
    
    stats = pool.get_pool_stats()
    
    return {
        "pool_name": pool_name,
        "requested_connections": count,
        "created_connections": len(created_connections),
        "pool_stats": stats.model_dump()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Connection Pooling Configuration",
        "available_pools": list(pool_manager.pools.keys()),
        "pool_types": {
            "default": "Standard configuration",
            "high_concurrency": "Optimized for high concurrent connections",
            "low_latency": "Optimized for minimal latency",
            "resource_constrained": "Minimal resource usage"
        },
        "endpoints": {
            "list_pools": "/pools",
            "pool_stats": "/pools/{pool_name}/stats",
            "pool_connections": "/pools/{pool_name}/connections",
            "execute_query": "/pools/{pool_name}/execute",
            "load_test": "/pools/{pool_name}/load-test",
            "compare_pools": "/pools/comparison",
            "reset_pool": "/pools/{pool_name}/reset"
        },
        "demo_endpoints": {
            "load_test_all": "/demo/load-test-all",
            "create_connections": "/demo/create-connections"
        },
        "features": [
            "Multiple pool configurations",
            "Connection lifecycle management",
            "Performance monitoring",
            "Load testing capabilities"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
