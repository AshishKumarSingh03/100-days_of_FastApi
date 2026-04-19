"""
Day 051 Solution: Advanced Database Optimization
Demonstrates advanced database optimization techniques and performance tuning.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced Database Optimization",
    description="Advanced database optimization techniques and performance tuning demonstration",
    version="1.0.0"
)

# Enums
class OptimizationType(str, Enum):
    INDEX_OPTIMIZATION = "index_optimization"
    QUERY_OPTIMIZATION = "query_optimization"
    PARTITIONING = "partitioning"
    CACHING = "caching"
    CONNECTION_POOLING = "connection_pooling"
    BULK_OPERATIONS = "bulk_operations"

class IndexType(str, Enum):
    BTREE = "btree"
    HASH = "hash"
    GIN = "gin"
    GIST = "gist"
    BRIN = "brin"

class QueryPlanType(str, Enum):
    SEQ_SCAN = "seq_scan"
    INDEX_SCAN = "index_scan"
    INDEX_ONLY_SCAN = "index_only_scan"
    BITMAP_SCAN = "bitmap_scan"
    NESTED_LOOP = "nested_loop"
    HASH_JOIN = "hash_join"
    MERGE_JOIN = "merge_join"

# Models
class DatabaseIndex(BaseModel):
    id: str
    name: str
    table_name: str
    columns: List[str]
    index_type: IndexType
    is_unique: bool = False
    is_partial: bool = False
    condition: Optional[str] = None
    size_bytes: int = 0
    created_at: datetime = Field(default_factory=datetime.now)

class QueryPlan(BaseModel):
    id: str
    query: str
    plan_type: QueryPlanType
    cost: float
    rows_estimated: int
    rows_actual: int
    execution_time_ms: float
    planning_time_ms: float
    operations: List[Dict[str, Any]] = []
    created_at: datetime = Field(default_factory=datetime.now)

class OptimizationRecommendation(BaseModel):
    id: str
    optimization_type: OptimizationType
    description: str
    impact: str  # high, medium, low
    estimated_improvement: str
    sql_command: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)

class PerformanceMetric(BaseModel):
    metric_name: str
    value: float
    unit: str
    timestamp: datetime = Field(default_factory=datetime.now)
    tags: Dict[str, str] = {}

# Database Optimizer
class DatabaseOptimizer:
    def __init__(self):
        self.indices = {}
        self.query_plans = {}
        self.recommendations = {}
        self.performance_metrics = {}
        self.connection_pool = ConnectionPool()
        self.query_cache = QueryCache()
        self.next_index_id = 1
        self.next_plan_id = 1
        self.next_rec_id = 1
    
    def create_index(self, table_name: str, columns: List[str], index_type: IndexType = IndexType.BTREE,
                    is_unique: bool = False, is_partial: bool = False, condition: str = None) -> str:
        """Create database index"""
        index_id = f"idx_{self.next_index_id:06d}"
        self.next_index_id += 1
        
        index = DatabaseIndex(
            id=index_id,
            name=f"idx_{table_name}_{'_'.join(columns)}",
            table_name=table_name,
            columns=columns,
            index_type=index_type,
            is_unique=is_unique,
            is_partial=is_partial,
            condition=condition,
            size_bytes=len(columns) * 1024  # Simulated size
        )
        
        self.indices[index_id] = index
        return index_id
    
    def analyze_query_plan(self, query: str) -> QueryPlan:
        """Analyze query execution plan"""
        plan_id = f"plan_{self.next_plan_id:06d}"
        self.next_plan_id += 1
        
        # Simulate query plan analysis
        plan_type = self._determine_plan_type(query)
        cost = self._estimate_cost(query, plan_type)
        rows_estimated = self._estimate_rows(query)
        
        plan = QueryPlan(
            id=plan_id,
            query=query,
            plan_type=plan_type,
            cost=cost,
            rows_estimated=rows_estimated,
            rows_actual=rows_estimated,  # In real scenario, this would be actual execution
            execution_time_ms=cost * 10,  # Simulated execution time
            planning_time_ms=cost * 2,
            operations=self._generate_operations(plan_type)
        )
        
        self.query_plans[plan_id] = plan
        return plan
    
    def _determine_plan_type(self, query: str) -> QueryPlanType:
        """Determine query plan type based on query"""
        query_lower = query.lower()
        
        if "where" in query_lower and any(col in query_lower for col in ["id", "primary", "key"]):
            return QueryPlanType.INDEX_SCAN
        elif "join" in query_lower:
            if "hash join" in query_lower:
                return QueryPlanType.HASH_JOIN
            elif "merge join" in query_lower:
                return QueryPlanType.MERGE_JOIN
            else:
                return QueryPlanType.NESTED_LOOP
        elif "bitmap" in query_lower:
            return QueryPlanType.BITMAP_SCAN
        elif "only" in query_lower and "index" in query_lower:
            return QueryPlanType.INDEX_ONLY_SCAN
        else:
            return QueryPlanType.SEQ_SCAN
    
    def _estimate_cost(self, query: str, plan_type: QueryPlanType) -> float:
        """Estimate query cost"""
        base_cost = 100.0
        
        cost_multipliers = {
            QueryPlanType.SEQ_SCAN: 1.0,
            QueryPlanType.INDEX_SCAN: 0.5,
            QueryPlanType.INDEX_ONLY_SCAN: 0.3,
            QueryPlanType.BITMAP_SCAN: 0.7,
            QueryPlanType.NESTED_LOOP: 2.0,
            QueryPlanType.HASH_JOIN: 1.5,
            QueryPlanType.MERGE_JOIN: 1.2
        }
        
        return base_cost * cost_multipliers.get(plan_type, 1.0)
    
    def _estimate_rows(self, query: str) -> int:
        """Estimate number of rows"""
        # Simulated row estimation
        if "limit" in query.lower():
            return 100
        elif "where" in query.lower():
            return 1000
        elif "join" in query.lower():
            return 5000
        else:
            return 10000
    
    def _generate_operations(self, plan_type: QueryPlanType) -> List[Dict[str, Any]]:
        """Generate operation details for plan"""
        operations = []
        
        if plan_type == QueryPlanType.INDEX_SCAN:
            operations.append({"type": "Index Scan", "cost": 10, "rows": 100})
            operations.append({"type": "Index Cond", "condition": "id = $1"})
        elif plan_type == QueryPlanType.SEQ_SCAN:
            operations.append({"type": "Seq Scan", "cost": 100, "rows": 10000})
        elif plan_type == QueryPlanType.HASH_JOIN:
            operations.append({"type": "Hash Join", "cost": 150, "rows": 5000})
            operations.append({"type": "Hash Cond", "condition": "users.id = orders.user_id"})
        
        return operations
    
    def generate_recommendations(self) -> List[OptimizationRecommendation]:
        """Generate optimization recommendations"""
        recommendations = []
        
        # Check for missing indexes
        missing_indices = self._find_missing_indices()
        for missing in missing_indices:
            rec_id = f"rec_{self.next_rec_id:06d}"
            self.next_rec_id += 1
            
            recommendation = OptimizationRecommendation(
                id=rec_id,
                optimization_type=OptimizationType.INDEX_OPTIMIZATION,
                description=f"Create index on {missing['table']}.{', '.join(missing['columns'])}",
                impact="high",
                estimated_improvement="50-80% faster queries",
                sql_command=f"CREATE INDEX idx_{missing['table']}_{missing['columns'][0]} ON {missing['table']} ({', '.join(missing['columns'])})"
            )
            
            recommendations.append(recommendation)
            self.recommendations[rec_id] = recommendation
        
        # Check for slow queries
        slow_queries = self._find_slow_queries()
        for query in slow_queries:
            rec_id = f"rec_{self.next_rec_id:06d}"
            self.next_rec_id += 1
            
            recommendation = OptimizationRecommendation(
                id=rec_id,
                optimization_type=OptimizationType.QUERY_OPTIMIZATION,
                description=f"Optimize slow query: {query['query'][:50]}...",
                impact="medium",
                estimated_improvement="20-40% faster execution",
                sql_command=self._suggest_query_rewrite(query['query'])
            )
            
            recommendations.append(recommendation)
            self.recommendations[rec_id] = recommendation
        
        return recommendations
    
    def _find_missing_indices(self) -> List[Dict[str, Any]]:
        """Find potentially missing indices"""
        # Simulated missing indices detection
        return [
            {"table": "users", "columns": ["email"]},
            {"table": "orders", "columns": ["user_id", "created_at"]},
            {"table": "products", "columns": ["category", "price"]}
        ]
    
    def _find_slow_queries(self) -> List[Dict[str, Any]]:
        """Find slow queries from plans"""
        slow_queries = []
        
        for plan in self.query_plans.values():
            if plan.execution_time_ms > 1000:  # Slower than 1 second
                slow_queries.append({
                    "query": plan.query,
                    "execution_time": plan.execution_time_ms,
                    "plan_type": plan.plan_type
                })
        
        return slow_queries
    
    def _suggest_query_rewrite(self, query: str) -> str:
        """Suggest query rewrite"""
        # Simple query rewrite suggestions
        if "SELECT *" in query:
            return "Replace SELECT * with specific columns"
        elif "WHERE" in query and "LIKE" in query:
            return "Consider using full-text search for LIKE operations"
        elif "ORDER BY" in query and "LIMIT" in query:
            return "Add index on ORDER BY columns"
        
        return "Review query structure and add appropriate indices"
    
    def optimize_table_partitioning(self, table_name: str, partition_key: str, 
                                   partition_type: str = "range") -> Dict[str, Any]:
        """Optimize table with partitioning"""
        return {
            "table_name": table_name,
            "partition_key": partition_key,
            "partition_type": partition_type,
            "estimated_performance_gain": "60-80% for large tables",
            "recommendation": f"Partition {table_name} by {partition_key} using {partition_type} strategy"
        }
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get database performance metrics"""
        return {
            "connection_pool": self.connection_pool.get_stats(),
            "query_cache": self.query_cache.get_stats(),
            "index_usage": self._get_index_usage_stats(),
            "query_performance": self._get_query_performance_stats()
        }
    
    def _get_index_usage_stats(self) -> Dict[str, Any]:
        """Get index usage statistics"""
        total_indices = len(self.indices)
        used_indices = total_indices // 2  # Simulated usage
        
        return {
            "total_indices": total_indices,
            "used_indices": used_indices,
            "unused_indices": total_indices - used_indices,
            "index_efficiency": (used_indices / total_indices * 100) if total_indices > 0 else 0
        }
    
    def _get_query_performance_stats(self) -> Dict[str, Any]:
        """Get query performance statistics"""
        if not self.query_plans:
            return {"total_queries": 0, "avg_execution_time": 0}
        
        total_queries = len(self.query_plans)
        avg_execution_time = sum(plan.execution_time_ms for plan in self.query_plans.values()) / total_queries
        
        return {
            "total_queries": total_queries,
            "avg_execution_time_ms": avg_execution_time,
            "slow_queries": len([p for p in self.query_plans.values() if p.execution_time_ms > 1000]),
            "fast_queries": len([p for p in self.query_plans.values() if p.execution_time_ms < 100])
        }

# Connection Pool
class ConnectionPool:
    def __init__(self, max_connections: int = 20):
        self.max_connections = max_connections
        self.active_connections = 0
        self.idle_connections = 0
        self.total_requests = 0
    
    def get_connection(self) -> bool:
        """Get connection from pool"""
        self.total_requests += 1
        
        if self.active_connections < self.max_connections:
            self.active_connections += 1
            return True
        else:
            return False
    
    def release_connection(self):
        """Release connection back to pool"""
        if self.active_connections > 0:
            self.active_connections -= 1
            self.idle_connections += 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Get connection pool statistics"""
        return {
            "max_connections": self.max_connections,
            "active_connections": self.active_connections,
            "idle_connections": self.idle_connections,
            "total_requests": self.total_requests,
            "pool_efficiency": (self.active_connections / self.max_connections * 100) if self.max_connections > 0 else 0
        }

# Query Cache
class QueryCache:
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.cache = {}
        self.hits = 0
        self.misses = 0
    
    def get(self, query_hash: str) -> Optional[Dict[str, Any]]:
        """Get cached query result"""
        if query_hash in self.cache:
            self.hits += 1
            return self.cache[query_hash]
        
        self.misses += 1
        return None
    
    def set(self, query_hash: str, result: Dict[str, Any]):
        """Cache query result"""
        if len(self.cache) >= self.max_size:
            # Remove oldest entry (simple LRU)
            oldest_key = next(iter(self.cache))
            del self.cache[oldest_key]
        
        self.cache[query_hash] = result
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.hits + self.misses
        hit_rate = (self.hits / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "cache_size": len(self.cache),
            "max_size": self.max_size,
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate_percent": hit_rate
        }

# Initialize optimizer
optimizer = DatabaseOptimizer()

# API Endpoints
@app.post("/optimization/indices")
async def create_index(table_name: str, columns: List[str], index_type: IndexType = IndexType.BTREE,
                     is_unique: bool = False, is_partial: bool = False, condition: str = None):
    """Create database index"""
    index_id = optimizer.create_index(
        table_name, columns, index_type, is_unique, is_partial, condition
    )
    return {"index_id": index_id, "message": "Index created successfully"}

@app.get("/optimization/indices")
async def list_indices():
    """List all indices"""
    return {"indices": [index.dict() for index in optimizer.indices.values()]}

@app.post("/optimization/analyze-query")
async def analyze_query(query: str):
    """Analyze query execution plan"""
    plan = optimizer.analyze_query_plan(query)
    return plan.dict()

@app.get("/optimization/recommendations")
async def get_recommendations():
    """Get optimization recommendations"""
    recommendations = optimizer.generate_recommendations()
    return {"recommendations": [rec.dict() for rec in recommendations]}

@app.post("/optimization/partitioning")
async def optimize_partitioning(table_name: str, partition_key: str, partition_type: str = "range"):
    """Optimize table with partitioning"""
    result = optimizer.optimize_table_partitioning(table_name, partition_key, partition_type)
    return result

@app.get("/optimization/metrics")
async def get_performance_metrics():
    """Get performance metrics"""
    return optimizer.get_performance_metrics()

# Demo endpoints
@app.post("/demo/setup-sample-data")
async def setup_sample_data():
    """Setup sample database data for optimization demo"""
    
    # Create sample indices
    index_ids = []
    
    # User indices
    user_index_id = optimizer.create_index("users", ["id"], IndexType.BTREE, is_unique=True)
    index_ids.append(user_index_id)
    
    email_index_id = optimizer.create_index("users", ["email"], IndexType.BTREE, is_unique=True)
    index_ids.append(email_index_id)
    
    # Order indices
    order_user_index = optimizer.create_index("orders", ["user_id"], IndexType.BTREE)
    index_ids.append(order_user_index)
    
    order_date_index = optimizer.create_index("orders", ["created_at"], IndexType.BTREE)
    index_ids.append(order_date_index)
    
    # Product indices
    product_category_index = optimizer.create_index("products", ["category"], IndexType.HASH)
    index_ids.append(product_category_index)
    
    # Analyze sample queries
    sample_queries = [
        "SELECT * FROM users WHERE email = 'test@example.com'",
        "SELECT * FROM orders WHERE user_id = 123 ORDER BY created_at DESC",
        "SELECT * FROM products WHERE category = 'electronics'",
        "SELECT u.*, o.total FROM users u JOIN orders o ON u.id = o.user_id WHERE u.status = 'active'",
        "SELECT * FROM orders WHERE created_at > '2023-01-01' AND total > 100"
    ]
    
    query_plans = []
    for query in sample_queries:
        plan = optimizer.analyze_query_plan(query)
        query_plans.append(plan)
    
    return {
        "message": "Sample data setup completed",
        "indices_created": len(index_ids),
        "queries_analyzed": len(query_plans),
        "index_ids": index_ids,
        "query_plans": [plan.dict() for plan in query_plans]
    }

@app.post("/demo/test-optimization")
async def test_optimization_strategies():
    """Test various optimization strategies"""
    
    # Test connection pooling
    connection_stats = []
    for i in range(50):
        success = optimizer.connection_pool.get_connection()
        if success:
            optimizer.connection_pool.release_connection()
    
    # Test query caching
    cache_stats = []
    test_queries = [
        "SELECT * FROM users WHERE id = 1",
        "SELECT * FROM users WHERE id = 1",  # Same query - should hit cache
        "SELECT * FROM products WHERE category = 'books'",
        "SELECT * FROM products WHERE category = 'books'"  # Same query - should hit cache
    ]
    
    for query in test_queries:
        query_hash = hash(query)
        cached_result = optimizer.query_cache.get(query_hash)
        if not cached_result:
            optimizer.query_cache.set(query_hash, {"result": f"Results for {query}"})
    
    # Generate recommendations
    recommendations = optimizer.generate_recommendations()
    
    return {
        "message": "Optimization strategies test completed",
        "connection_pool": optimizer.connection_pool.get_stats(),
        "query_cache": optimizer.query_cache.get_stats(),
        "recommendations": [rec.dict() for rec in recommendations],
        "performance_metrics": optimizer.get_performance_metrics()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced Database Optimization",
        "optimization_types": [t.value for t in OptimizationType],
        "index_types": [t.value for t in IndexType],
        "query_plan_types": [t.value for t in QueryPlanType],
        "endpoints": {
            "indices": {
                "create": "POST /optimization/indices",
                "list": "GET /optimization/indices"
            },
            "queries": {
                "analyze": "POST /optimization/analyze-query"
            },
            "recommendations": {
                "list": "GET /optimization/recommendations"
            },
            "partitioning": {
                "optimize": "POST /optimization/partitioning"
            },
            "metrics": {
                "get": "GET /optimization/metrics"
            }
        },
        "demo": {
            "setup_data": "/demo/setup-sample-data",
            "test_optimization": "/demo/test-optimization"
        },
        "features": [
            "Index optimization",
            "Query plan analysis",
            "Performance recommendations",
            "Table partitioning",
            "Connection pooling",
            "Query caching",
            "Performance monitoring"
        ],
        "optimization_techniques": {
            "index_optimization": "Create appropriate indexes for faster queries",
            "query_optimization": "Rewrite queries for better performance",
            "partitioning": "Split large tables for better performance",
            "caching": "Cache frequently accessed data",
            "connection_pooling": "Manage database connections efficiently"
        },
        "performance_metrics": {
            "query_execution_time": "Time taken to execute queries",
            "index_usage": "How effectively indexes are used",
            "connection_efficiency": "Database connection utilization",
            "cache_hit_rate": "Effectiveness of query caching"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
