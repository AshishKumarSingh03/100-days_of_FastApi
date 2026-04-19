"""
Example 3: Query Optimization with Indexing
Demonstrates query optimization techniques and index management.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

app = FastAPI(title="Query Optimization with Indexing")

# Enums
class IndexType(str, Enum):
    BTREE = "btree"
    HASH = "hash"
    GIN = "gin"
    GIST = "gist"
    BRIN = "brin"

class QueryPlanType(str, Enum):
    INDEX_SCAN = "Index Scan"
    SEQ_SCAN = "Seq Scan"
    BITMAP_SCAN = "Bitmap Scan"
    INDEX_ONLY_SCAN = "Index Only Scan"

# Models
class IndexDefinition(BaseModel):
    name: str
    table_name: str
    columns: List[str]
    index_type: IndexType = IndexType.BTREE
    unique: bool = False
    partial: Optional[str] = None
    description: Optional[str] = None

class QueryPlan(BaseModel):
    query: str
    plan_type: QueryPlanType
    execution_time_ms: float
    planning_time_ms: float
    total_cost: float
    rows_estimated: int
    rows_actual: int
    index_used: Optional[str] = None
    plan_details: List[Dict[str, Any]]

class OptimizationSuggestion(BaseModel):
    query: str
    issue: str
    suggestion: str
    impact: str
    index_recommendation: Optional[IndexDefinition] = None

class PerformanceMetrics(BaseModel):
    query: str
    execution_time_ms: float
    rows_returned: int
    index_usage: bool
    table_size_mb: float

# Mock query optimization system
class QueryOptimizer:
    def __init__(self):
        self.tables = {
            "users": {
                "columns": ["id", "username", "email", "full_name", "created_at"],
                "row_count": 10000,
                "size_mb": 50.0
            },
            "posts": {
                "columns": ["id", "title", "content", "user_id", "created_at", "tags"],
                "row_count": 50000,
                "size_mb": 200.0
            },
            "comments": {
                "columns": ["id", "post_id", "user_id", "content", "created_at"],
                "row_count": 100000,
                "size_mb": 150.0
            }
        }
        
        self.indexes = {
            "ix_users_email": IndexDefinition(
                name="ix_users_email",
                table_name="users",
                columns=["email"],
                unique=True,
                description="Unique index on email for fast lookups"
            ),
            "ix_users_username": IndexDefinition(
                name="ix_users_username",
                table_name="users",
                columns=["username"],
                unique=True,
                description="Unique index on username"
            ),
            "ix_users_created_at": IndexDefinition(
                name="ix_users_created_at",
                table_name="users",
                columns=["created_at"],
                description="Index on created_at for ordering"
            ),
            "ix_posts_user_id": IndexDefinition(
                name="ix_posts_user_id",
                table_name="posts",
                columns=["user_id"],
                description="Index on user_id for foreign key lookups"
            ),
            "ix_posts_created_at": IndexDefinition(
                name="ix_posts_created_at",
                table_name="posts",
                columns=["created_at"],
                description="Index on created_at for ordering"
            ),
            "ix_posts_user_created": IndexDefinition(
                name="ix_posts_user_created",
                table_name="posts",
                columns=["user_id", "created_at"],
                description="Composite index for user posts ordered by date"
            ),
            "ix_posts_tags": IndexDefinition(
                name="ix_posts_tags",
                table_name="posts",
                columns=["tags"],
                index_type=IndexType.GIN,
                description="GIN index for array column tags"
            ),
            "ix_comments_post_id": IndexDefinition(
                name="ix_comments_post_id",
                table_name="comments",
                columns=["post_id"],
                description="Index on post_id for foreign key lookups"
            )
        }
        
        self.query_history: List[PerformanceMetrics] = []
    
    def analyze_query(self, query: str, params: Dict[str, Any] = None) -> QueryPlan:
        """Analyze query and generate execution plan"""
        # Simulate query analysis
        planning_time = 0.1
        execution_time = 0.5
        total_cost = 100.0
        rows_estimated = 100
        rows_actual = 100
        
        plan_type = QueryPlanType.SEQ_SCAN
        index_used = None
        plan_details = []
        
        # Determine plan type based on query and available indexes
        if "users" in query.lower():
            if "WHERE email =" in query.lower():
                plan_type = QueryPlanType.INDEX_SCAN
                index_used = "ix_users_email"
                execution_time = 0.01
                total_cost = 1.5
                rows_estimated = 1
                rows_actual = 1
                plan_details = [{
                    "node_type": "Index Scan",
                    "index_name": "ix_users_email",
                    "cost": 1.5,
                    "rows": 1
                }]
            elif "WHERE username =" in query.lower():
                plan_type = QueryPlanType.INDEX_SCAN
                index_used = "ix_users_username"
                execution_time = 0.01
                total_cost = 1.5
                rows_estimated = 1
                rows_actual = 1
                plan_details = [{
                    "node_type": "Index Scan",
                    "index_name": "ix_users_username",
                    "cost": 1.5,
                    "rows": 1
                }]
            elif "ORDER BY created_at" in query.lower():
                plan_type = QueryPlanType.INDEX_SCAN
                index_used = "ix_users_created_at"
                execution_time = 2.0
                total_cost = 50.0
                rows_estimated = 10000
                rows_actual = 10000
                plan_details = [{
                    "node_type": "Index Scan",
                    "index_name": "ix_users_created_at",
                    "cost": 50.0,
                    "rows": 10000
                }]
            else:
                plan_details = [{
                    "node_type": "Seq Scan",
                    "table_name": "users",
                    "cost": 100.0,
                    "rows": 10000
                }]
        
        elif "posts" in query.lower():
            if "WHERE user_id =" in query.lower():
                plan_type = QueryPlanType.INDEX_SCAN
                index_used = "ix_posts_user_id"
                execution_time = 0.5
                total_cost = 25.0
                rows_estimated = 50
                rows_actual = 50
                plan_details = [{
                    "node_type": "Index Scan",
                    "index_name": "ix_posts_user_id",
                    "cost": 25.0,
                    "rows": 50
                }]
            elif "WHERE user_id = AND ORDER BY created_at" in query.lower():
                plan_type = QueryPlanType.INDEX_SCAN
                index_used = "ix_posts_user_created"
                execution_time = 0.3
                total_cost = 20.0
                rows_estimated = 50
                rows_actual = 50
                plan_details = [{
                    "node_type": "Index Scan",
                    "index_name": "ix_posts_user_created",
                    "cost": 20.0,
                    "rows": 50
                }]
            elif "WHERE tags @>" in query.lower():
                plan_type = QueryPlanType.BITMAP_SCAN
                index_used = "ix_posts_tags"
                execution_time = 1.0
                total_cost = 30.0
                rows_estimated = 100
                rows_actual = 100
                plan_details = [{
                    "node_type": "Bitmap Index Scan",
                    "index_name": "ix_posts_tags",
                    "cost": 30.0,
                    "rows": 100
                }]
            else:
                plan_details = [{
                    "node_type": "Seq Scan",
                    "table_name": "posts",
                    "cost": 200.0,
                    "rows": 50000
                }]
        
        return QueryPlan(
            query=query,
            plan_type=plan_type,
            execution_time_ms=execution_time * 1000,
            planning_time_ms=planning_time * 1000,
            total_cost=total_cost,
            rows_estimated=rows_estimated,
            rows_actual=rows_actual,
            index_used=index_used,
            plan_details=plan_details
        )
    
    def suggest_optimizations(self, query: str) -> List[OptimizationSuggestion]:
        """Suggest optimizations for query"""
        suggestions = []
        
        # Check for missing indexes
        if "users" in query.lower():
            if "WHERE full_name =" in query.lower():
                suggestions.append(OptimizationSuggestion(
                    query=query,
                    issue="No index on full_name column",
                    suggestion="Create index on users.full_name",
                    impact="High - will reduce query time from full table scan to index lookup",
                    index_recommendation=IndexDefinition(
                        name="ix_users_full_name",
                        table_name="users",
                        columns=["full_name"],
                        description="Index on full_name for equality searches"
                    )
                ))
            
            if "WHERE username LIKE" in query.lower():
                suggestions.append(OptimizationSuggestion(
                    query=query,
                    issue="LIKE query without proper indexing",
                    suggestion="Use trigram index or full-text search for pattern matching",
                    impact="Medium - will improve pattern matching performance"
                ))
        
        elif "posts" in query.lower():
            if "WHERE title LIKE" in query.lower():
                suggestions.append(OptimizationSuggestion(
                    query=query,
                    issue="LIKE query on title column",
                    suggestion="Create trigram index or use full-text search",
                    impact="High - will significantly improve text search performance",
                    index_recommendation=IndexDefinition(
                        name="ix_posts_title_trgm",
                        table_name="posts",
                        columns=["title"],
                        index_type=IndexType.GIST,
                        description="Trigram index for title pattern matching"
                    )
                ))
            
            if "WHERE content LIKE" in query.lower():
                suggestions.append(OptimizationSuggestion(
                    query=query,
                    issue="LIKE query on large content column",
                    suggestion="Use full-text search instead of LIKE",
                    impact="High - full-text search is optimized for large text fields"
                ))
        
        # Check for missing composite indexes
        if "WHERE user_id = AND ORDER BY created_at" not in query.lower() and \
           "WHERE user_id =" in query.lower() and \
           "ORDER BY created_at" in query.lower():
            suggestions.append(OptimizationSuggestion(
                query=query,
                issue="Separate indexes on user_id and created_at",
                suggestion="Create composite index on (user_id, created_at)",
                impact="High - will avoid sorting overhead",
                index_recommendation=IndexDefinition(
                    name="ix_posts_user_created_composite",
                    table_name="posts",
                    columns=["user_id", "created_at"],
                    description="Composite index for user posts with ordering"
                )
            ))
        
        return suggestions
    
    def create_index(self, index_def: IndexDefinition) -> bool:
        """Create new index"""
        self.indexes[index_def.name] = index_def
        return True
    
    def drop_index(self, index_name: str) -> bool:
        """Drop index"""
        if index_name in self.indexes:
            del self.indexes[index_name]
            return True
        return False
    
    def list_indexes(self) -> List[IndexDefinition]:
        """List all indexes"""
        return list(self.indexes.values())
    
    def get_table_indexes(self, table_name: str) -> List[IndexDefinition]:
        """Get indexes for specific table"""
        return [idx for idx in self.indexes.values() if idx.table_name == table_name]
    
    def record_query_performance(self, query: str, execution_time_ms: float, rows_returned: int, index_used: bool):
        """Record query performance metrics"""
        table_name = None
        if "users" in query.lower():
            table_name = "users"
        elif "posts" in query.lower():
            table_name = "posts"
        elif "comments" in query.lower():
            table_name = "comments"
        
        table_size = self.tables.get(table_name, {}).get("size_mb", 0)
        
        metrics = PerformanceMetrics(
            query=query,
            execution_time_ms=execution_time_ms,
            rows_returned=rows_returned,
            index_usage=index_used,
            table_size_mb=table_size
        )
        
        self.query_history.append(metrics)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary"""
        if not self.query_history:
            return {"message": "No query history available"}
        
        total_queries = len(self.query_history)
        avg_execution_time = sum(q.execution_time_ms for q in self.query_history) / total_queries
        index_usage_rate = sum(1 for q in self.query_history if q.index_usage) / total_queries
        
        return {
            "total_queries": total_queries,
            "average_execution_time_ms": avg_execution_time,
            "index_usage_rate": index_usage_rate,
            "slowest_query": max(self.query_history, key=lambda x: x.execution_time_ms),
            "fastest_query": min(self.query_history, key=lambda x: x.execution_time_ms)
        }

# Initialize optimizer
query_optimizer = QueryOptimizer()

# Endpoints
@app.post("/analyze-query", response_model=QueryPlan)
async def analyze_query(query: str, params: Dict[str, Any] = None):
    """Analyze query execution plan"""
    plan = query_optimizer.analyze_query(query, params)
    
    # Record performance
    query_optimizer.record_query_performance(
        query, 
        plan.execution_time_ms, 
        plan.rows_actual, 
        plan.index_used is not None
    )
    
    return plan

@app.post("/suggest-optimizations", response_model=List[OptimizationSuggestion])
async def suggest_optimizations(query: str):
    """Get optimization suggestions for query"""
    return query_optimizer.suggest_optimizations(query)

@app.get("/indexes", response_model=List[IndexDefinition])
async def list_indexes():
    """List all database indexes"""
    return query_optimizer.list_indexes()

@app.get("/indexes/table/{table_name}", response_model=List[IndexDefinition])
async def get_table_indexes(table_name: str):
    """Get indexes for specific table"""
    return query_optimizer.get_table_indexes(table_name)

@app.post("/indexes", response_model=IndexDefinition)
async def create_index(index_def: IndexDefinition):
    """Create new index"""
    success = query_optimizer.create_index(index_def)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to create index")
    
    return index_def

@app.delete("/indexes/{index_name}")
async def drop_index(index_name: str):
    """Drop index"""
    success = query_optimizer.drop_index(index_name)
    
    if not success:
        raise HTTPException(status_code=404, detail="Index not found")
    
    return {"message": f"Index {index_name} dropped successfully"}

@app.get("/performance/summary")
async def get_performance_summary():
    """Get query performance summary"""
    return query_optimizer.get_performance_summary()

@app.get("/performance/history")
async def get_performance_history():
    """Get query performance history"""
    return {
        "history": query_optimizer.query_history,
        "total_queries": len(query_optimizer.query_history)
    }

# Demo endpoints
@app.post("/demo/analyze-sample-queries")
async def analyze_sample_queries():
    """Analyze sample queries to demonstrate optimization"""
    sample_queries = [
        "SELECT * FROM users WHERE email = 'test@example.com'",
        "SELECT * FROM users WHERE full_name = 'John Doe'",
        "SELECT * FROM posts WHERE user_id = 1 ORDER BY created_at DESC",
        "SELECT * FROM posts WHERE user_id = 1",
        "SELECT * FROM posts WHERE tags @> ARRAY['fastapi']",
        "SELECT * FROM posts WHERE title LIKE '%tutorial%'"
    ]
    
    results = []
    for query in sample_queries:
        plan = query_optimizer.analyze_query(query)
        suggestions = query_optimizer.suggest_optimizations(query)
        
        results.append({
            "query": query,
            "plan": plan.model_dump(),
            "suggestions": [s.model_dump() for s in suggestions]
        })
    
    return {
        "message": "Analyzed sample queries",
        "results": results,
        "summary": query_optimizer.get_performance_summary()
    }

@app.post("/demo/create-missing-indexes")
async def create_missing_indexes():
    """Create recommended indexes for common queries"""
    missing_indexes = [
        IndexDefinition(
            name="ix_users_full_name",
            table_name="users",
            columns=["full_name"],
            description="Index on full_name for equality searches"
        ),
        IndexDefinition(
            name="ix_posts_title_trgm",
            table_name="posts",
            columns=["title"],
            index_type=IndexType.GIST,
            description="Trigram index for title pattern matching"
        )
    ]
    
    created_indexes = []
    for index_def in missing_indexes:
        if query_optimizer.create_index(index_def):
            created_indexes.append(index_def)
    
    return {
        "message": f"Created {len(created_indexes)} missing indexes",
        "indexes": [idx.model_dump() for idx in created_indexes]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Query Optimization with Indexing",
        "features": [
            "Query plan analysis",
            "Index management",
            "Performance monitoring",
            "Optimization suggestions"
        ],
        "endpoints": {
            "analyze_query": "/analyze-query",
            "suggest_optimizations": "/suggest-optimizations",
            "list_indexes": "/indexes",
            "table_indexes": "/indexes/table/{table_name}",
            "create_index": "/indexes",
            "drop_index": "/indexes/{index_name}",
            "performance_summary": "/performance/summary",
            "performance_history": "/performance/history"
        },
        "demo_endpoints": {
            "analyze_sample_queries": "/demo/analyze-sample-queries",
            "create_missing_indexes": "/demo/create-missing-indexes"
        },
        "index_types": [idx_type.value for idx_type in IndexType],
        "plan_types": [plan_type.value for plan_type in QueryPlanType]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
