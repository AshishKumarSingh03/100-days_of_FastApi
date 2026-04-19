"""
Day 057 Solution: Advanced API Performance Optimization
Demonstrates comprehensive performance optimization techniques and monitoring.
"""

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import time

app = FastAPI(
    title="Advanced API Performance Optimization",
    description="Comprehensive performance optimization techniques and monitoring demonstration",
    version="1.0.0"
)

# Enums
class OptimizationType(str, Enum):
    DATABASE = "database"
    CACHING = "caching"
    COMPRESSION = "compression"
    LAZY_LOADING = "lazy_loading"
    BATCHING = "batching"
    ASYNC_PROCESSING = "async_processing"

class PerformanceMetric(str, Enum):
    RESPONSE_TIME = "response_time"
    THROUGHPUT = "throughput"
    MEMORY_USAGE = "memory_usage"
    CPU_USAGE = "cpu_usage"
    ERROR_RATE = "error_rate"
    CACHE_HIT_RATE = "cache_hit_rate"

class OptimizationLevel(str, Enum):
    BASIC = "basic"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

# Models
class PerformanceProfile(BaseModel):
    id: str
    name: str
    endpoint: str
    method: str
    baseline_metrics: Dict[str, float]
    optimized_metrics: Dict[str, float]
    improvements: Dict[str, float]
    optimizations_applied: List[str]
    created_at: datetime = Field(default_factory=datetime.now)

class OptimizationRule(BaseModel):
    id: str
    name: str
    optimization_type: OptimizationType
    condition: str
    action: str
    impact_level: OptimizationLevel
    estimated_improvement: float
    enabled: bool = True

class PerformanceReport(BaseModel):
    id: str
    endpoint: str
    timestamp: datetime = Field(default_factory=datetime.now)
    response_time_ms: float
    memory_usage_mb: float
    cpu_usage_percent: float
    cache_hit_rate: float
    error_count: int
    request_count: int

class CacheEntry(BaseModel):
    key: str
    value: Any
    created_at: datetime = Field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    hit_count: int = 0
    size_bytes: int = 0

# Performance Optimizer
class PerformanceOptimizer:
    def __init__(self):
        self.profiles = {}
        self.rules = {}
        self.reports = {}
        self.cache = {}
        self.metrics = {}
        self.next_profile_id = 1
        self.next_rule_id = 1
        self.next_report_id = 1
        self.optimization_history = []
    
    def create_performance_profile(self, name: str, endpoint: str, method: str,
                               baseline_metrics: Dict[str, float]) -> str:
        """Create performance profile"""
        profile_id = f"profile_{self.next_profile_id:06d}"
        self.next_profile_id += 1
        
        profile = PerformanceProfile(
            id=profile_id,
            name=name,
            endpoint=endpoint,
            method=method,
            baseline_metrics=baseline_metrics,
            optimized_metrics={},
            improvements={},
            optimizations_applied=[]
        )
        
        self.profiles[profile_id] = profile
        return profile_id
    
    def create_optimization_rule(self, name: str, optimization_type: OptimizationType,
                              condition: str, action: str, impact_level: OptimizationLevel,
                              estimated_improvement: float) -> str:
        """Create optimization rule"""
        rule_id = f"rule_{self.next_rule_id:06d}"
        self.next_rule_id += 1
        
        rule = OptimizationRule(
            id=rule_id,
            name=name,
            optimization_type=optimization_type,
            condition=condition,
            action=action,
            impact_level=impact_level,
            estimated_improvement=estimated_improvement
        )
        
        self.rules[rule_id] = rule
        return rule_id
    
    def apply_optimizations(self, profile_id: str) -> PerformanceProfile:
        """Apply optimizations to performance profile"""
        if profile_id not in self.profiles:
            raise ValueError(f"Profile {profile_id} not found")
        
        profile = self.profiles[profile_id]
        optimized_metrics = profile.baseline_metrics.copy()
        optimizations_applied = []
        
        # Apply applicable rules
        for rule in self.rules.values():
            if not rule.enabled:
                continue
            
            if self._evaluate_condition(rule.condition, profile):
                improvement = await self._apply_optimization_rule(rule, profile)
                if improvement:
                    optimized_metrics.update(improvement)
                    optimizations_applied.append(rule.name)
        
        # Calculate improvements
        improvements = {}
        for metric, baseline_value in profile.baseline_metrics.items():
            if metric in optimized_metrics:
                optimized_value = optimized_metrics[metric]
                improvement_percent = ((baseline_value - optimized_value) / baseline_value) * 100
                improvements[metric] = improvement_percent
        
        # Update profile
        profile.optimized_metrics = optimized_metrics
        profile.improvements = improvements
        profile.optimizations_applied = optimizations_applied
        
        return profile
    
    def _evaluate_condition(self, condition: str, profile: PerformanceProfile) -> bool:
        """Evaluate rule condition"""
        # Simplified condition evaluation
        if "response_time" in condition and "slow" in condition:
            return profile.baseline_metrics.get("response_time_ms", 0) > 1000
        
        if "memory_usage" in condition and "high" in condition:
            return profile.baseline_metrics.get("memory_usage_mb", 0) > 100
        
        if "endpoint" in condition:
            endpoint_pattern = condition.split("'")[1]
            return endpoint_pattern in profile.endpoint
        
        return True
    
    async def _apply_optimization_rule(self, rule: OptimizationRule, 
                                   profile: PerformanceProfile) -> Dict[str, float]:
        """Apply single optimization rule"""
        improvements = {}
        
        if rule.optimization_type == OptimizationType.DATABASE:
            improvements = await self._apply_database_optimization(rule, profile)
        elif rule.optimization_type == OptimizationType.CACHING:
            improvements = await self._apply_caching_optimization(rule, profile)
        elif rule.optimization_type == OptimizationType.COMPRESSION:
            improvements = await self._apply_compression_optimization(rule, profile)
        elif rule.optimization_type == OptimizationType.LAZY_LOADING:
            improvements = await self._apply_lazy_loading_optimization(rule, profile)
        elif rule.optimization_type == OptimizationType.BATCHING:
            improvements = await self._apply_batching_optimization(rule, profile)
        elif rule.optimization_type == OptimizationType.ASYNC_PROCESSING:
            improvements = await self._apply_async_optimization(rule, profile)
        
        return improvements
    
    async def _apply_database_optimization(self, rule: OptimizationRule, 
                                       profile: PerformanceProfile) -> Dict[str, float]:
        """Apply database optimization"""
        improvements = {}
        
        if "index" in rule.action:
            # Simulate index optimization
            improvements["response_time_ms"] = profile.baseline_metrics.get("response_time_ms", 1000) * 0.7
            improvements["cpu_usage_percent"] = profile.baseline_metrics.get("cpu_usage_percent", 50) * 0.8
        
        elif "query" in rule.action:
            # Simulate query optimization
            improvements["response_time_ms"] = profile.baseline_metrics.get("response_time_ms", 1000) * 0.6
            improvements["memory_usage_mb"] = profile.baseline_metrics.get("memory_usage_mb", 100) * 0.9
        
        return improvements
    
    async def _apply_caching_optimization(self, rule: OptimizationRule, 
                                     profile: PerformanceProfile) -> Dict[str, float]:
        """Apply caching optimization"""
        improvements = {}
        
        # Simulate cache hit improvement
        cache_hit_improvement = 0.3 * rule.estimated_improvement
        improvements["response_time_ms"] = profile.baseline_metrics.get("response_time_ms", 1000) * (1 - cache_hit_improvement)
        improvements["cache_hit_rate"] = 85.0  # Simulated cache hit rate
        
        return improvements
    
    async def _apply_compression_optimization(self, rule: OptimizationRule, 
                                         profile: PerformanceProfile) -> Dict[str, float]:
        """Apply compression optimization"""
        improvements = {}
        
        # Simulate bandwidth savings
        improvements["response_time_ms"] = profile.baseline_metrics.get("response_time_ms", 1000) * 0.95
        improvements["memory_usage_mb"] = profile.baseline_metrics.get("memory_usage_mb", 100) * 0.8
        
        return improvements
    
    async def _apply_lazy_loading_optimization(self, rule: OptimizationRule, 
                                         profile: PerformanceProfile) -> Dict[str, float]:
        """Apply lazy loading optimization"""
        improvements = {}
        
        # Simulate lazy loading benefits
        improvements["response_time_ms"] = profile.baseline_metrics.get("response_time_ms", 1000) * 0.8
        improvements["memory_usage_mb"] = profile.baseline_metrics.get("memory_usage_mb", 100) * 0.6
        
        return improvements
    
    async def _apply_batching_optimization(self, rule: OptimizationRule, 
                                      profile: PerformanceProfile) -> Dict[str, float]:
        """Apply batching optimization"""
        improvements = {}
        
        # Simulate batching benefits
        improvements["response_time_ms"] = profile.baseline_metrics.get("response_time_ms", 1000) * 0.5
        improvements["throughput"] = profile.baseline_metrics.get("throughput", 100) * 2.0
        
        return improvements
    
    async def _apply_async_optimization(self, rule: OptimizationRule, 
                                    profile: PerformanceProfile) -> Dict[str, float]:
        """Apply async processing optimization"""
        improvements = {}
        
        # Simulate async benefits
        improvements["response_time_ms"] = profile.baseline_metrics.get("response_time_ms", 1000) * 0.4
        improvements["throughput"] = profile.baseline_metrics.get("throughput", 100) * 2.5
        
        return improvements
    
    def record_performance_report(self, endpoint: str, response_time_ms: float,
                             memory_usage_mb: float, cpu_usage_percent: float,
                             cache_hit_rate: float, error_count: int = 0,
                             request_count: int = 1) -> str:
        """Record performance report"""
        report_id = f"report_{self.next_report_id:06d}"
        self.next_report_id += 1
        
        report = PerformanceReport(
            id=report_id,
            endpoint=endpoint,
            response_time_ms=response_time_ms,
            memory_usage_mb=memory_usage_mb,
            cpu_usage_percent=cpu_usage_percent,
            cache_hit_rate=cache_hit_rate,
            error_count=error_count,
            request_count=request_count
        )
        
        self.reports[report_id] = report
        
        # Update metrics
        self._update_metrics(endpoint, report)
        
        return report_id
    
    def _update_metrics(self, endpoint: str, report: PerformanceReport):
        """Update aggregated metrics"""
        if endpoint not in self.metrics:
            self.metrics[endpoint] = {
                "total_requests": 0,
                "total_response_time": 0,
                "total_memory_usage": 0,
                "total_cpu_usage": 0,
                "total_cache_hits": 0,
                "total_errors": 0
            }
        
        metrics = self.metrics[endpoint]
        metrics["total_requests"] += report.request_count
        metrics["total_response_time"] += report.response_time_ms * report.request_count
        metrics["total_memory_usage"] += report.memory_usage_mb * report.request_count
        metrics["total_cpu_usage"] += report.cpu_usage_percent * report.request_count
        metrics["total_cache_hits"] += report.cache_hit_rate * report.request_count
        metrics["total_errors"] += report.error_count
    
    def get_performance_summary(self, endpoint: str = None) -> Dict[str, Any]:
        """Get performance summary"""
        if endpoint:
            return self._get_endpoint_summary(endpoint)
        
        # Get summary for all endpoints
        summaries = {}
        for ep in self.metrics.keys():
            summaries[ep] = self._get_endpoint_summary(ep)
        
        return summaries
    
    def _get_endpoint_summary(self, endpoint: str) -> Dict[str, Any]:
        """Get summary for specific endpoint"""
        if endpoint not in self.metrics:
            return {}
        
        metrics = self.metrics[endpoint]
        total_requests = metrics["total_requests"]
        
        if total_requests == 0:
            return {"endpoint": endpoint, "total_requests": 0}
        
        return {
            "endpoint": endpoint,
            "total_requests": total_requests,
            "average_response_time_ms": metrics["total_response_time"] / total_requests,
            "average_memory_usage_mb": metrics["total_memory_usage"] / total_requests,
            "average_cpu_usage_percent": metrics["total_cpu_usage"] / total_requests,
            "average_cache_hit_rate": metrics["total_cache_hits"] / total_requests,
            "error_rate": (metrics["total_errors"] / total_requests) * 100,
            "performance_score": self._calculate_performance_score(metrics)
        }
    
    def _calculate_performance_score(self, metrics: Dict[str, float]) -> float:
        """Calculate overall performance score"""
        total_requests = metrics["total_requests"]
        if total_requests == 0:
            return 0
        
        avg_response_time = metrics["total_response_time"] / total_requests
        avg_memory = metrics["total_memory_usage"] / total_requests
        avg_cpu = metrics["total_cpu_usage"] / total_requests
        error_rate = (metrics["total_errors"] / total_requests) * 100
        
        # Performance score (0-100, higher is better)
        score = 100
        
        # Response time component (40% weight)
        if avg_response_time > 2000:
            score -= 40
        elif avg_response_time > 1000:
            score -= 25
        elif avg_response_time > 500:
            score -= 10
        
        # Memory usage component (20% weight)
        if avg_memory > 500:
            score -= 20
        elif avg_memory > 200:
            score -= 10
        elif avg_memory > 100:
            score -= 5
        
        # CPU usage component (20% weight)
        if avg_cpu > 80:
            score -= 20
        elif avg_cpu > 60:
            score -= 10
        elif avg_cpu > 40:
            score -= 5
        
        # Error rate component (20% weight)
        if error_rate > 10:
            score -= 20
        elif error_rate > 5:
            score -= 10
        elif error_rate > 1:
            score -= 5
        
        return max(0, score)
    
    def get_optimization_recommendations(self, endpoint: str) -> List[Dict[str, Any]]:
        """Get optimization recommendations for endpoint"""
        if endpoint not in self.metrics:
            return []
        
        metrics = self.metrics[endpoint]
        summary = self._get_endpoint_summary(endpoint)
        recommendations = []
        
        # Response time recommendations
        if summary["average_response_time_ms"] > 1000:
            recommendations.append({
                "type": "response_time",
                "priority": "high",
                "description": "Response time is slow",
                "recommendations": [
                    "Add database indexes",
                    "Implement caching",
                    "Optimize queries",
                    "Use async processing"
                ],
                "estimated_improvement": "30-60%"
            })
        
        # Memory usage recommendations
        if summary["average_memory_usage_mb"] > 200:
            recommendations.append({
                "type": "memory_usage",
                "priority": "medium",
                "description": "High memory usage detected",
                "recommendations": [
                    "Implement lazy loading",
                    "Use streaming responses",
                    "Optimize data structures",
                    "Add memory pooling"
                ],
                "estimated_improvement": "20-40%"
            })
        
        # CPU usage recommendations
        if summary["average_cpu_usage_percent"] > 70:
            recommendations.append({
                "type": "cpu_usage",
                "priority": "high",
                "description": "High CPU usage detected",
                "recommendations": [
                    "Implement caching",
                    "Use connection pooling",
                    "Optimize algorithms",
                    "Add load balancing"
                ],
                "estimated_improvement": "25-50%"
            })
        
        # Error rate recommendations
        if summary["error_rate"] > 5:
            recommendations.append({
                "type": "error_rate",
                "priority": "critical",
                "description": "High error rate detected",
                "recommendations": [
                    "Add input validation",
                    "Implement retry logic",
                    "Add circuit breakers",
                    "Improve error handling"
                ],
                "estimated_improvement": "50-80%"
            })
        
        return recommendations

# Initialize performance optimizer
optimizer = PerformanceOptimizer()

# Create default optimization rules
optimizer.create_optimization_rule(
    "Database Index Optimization",
    OptimizationType.DATABASE,
    "response_time > 1000",
    "Add database indexes",
    OptimizationLevel.INTERMEDIATE,
    30.0
)

optimizer.create_optimization_rule(
    "Response Caching",
    OptimizationType.CACHING,
    "endpoint contains 'api'",
    "Implement response caching",
    OptimizationLevel.BASIC,
    25.0
)

optimizer.create_optimization_rule(
    "Lazy Loading",
    OptimizationType.LAZY_LOADING,
    "memory_usage > 100",
    "Implement lazy loading for large datasets",
    OptimizationLevel.ADVANCED,
    20.0
)

# Performance monitoring middleware
@app.middleware("http")
async def performance_middleware(request: Request, call_next):
    """Performance monitoring middleware"""
    start_time = time.time()
    
    # Simulate resource usage
    import random
    initial_memory = random.uniform(50, 150)
    initial_cpu = random.uniform(20, 60)
    
    try:
        response = await call_next(request)
        
        # Calculate metrics
        end_time = time.time()
        response_time_ms = (end_time - start_time) * 1000
        
        # Simulate resource changes
        memory_usage = initial_memory + random.uniform(-10, 50)
        cpu_usage = initial_cpu + random.uniform(-5, 20)
        cache_hit_rate = random.uniform(60, 95)
        
        # Record performance report
        optimizer.record_performance_report(
            endpoint=str(request.url.path),
            response_time_ms=response_time_ms,
            memory_usage_mb=memory_usage,
            cpu_usage_percent=cpu_usage,
            cache_hit_rate=cache_hit_rate
        )
        
        # Add performance headers
        response.headers["X-Response-Time"] = f"{response_time_ms:.2f}ms"
        response.headers["X-Memory-Usage"] = f"{memory_usage:.2f}MB"
        response.headers["X-CPU-Usage"] = f"{cpu_usage:.2f}%"
        response.headers["X-Cache-Hit-Rate"] = f"{cache_hit_rate:.1f}%"
        
        return response
    
    except Exception as e:
        # Record error
        end_time = time.time()
        response_time_ms = (end_time - start_time) * 1000
        
        optimizer.record_performance_report(
            endpoint=str(request.url.path),
            response_time_ms=response_time_ms,
            memory_usage_mb=initial_memory,
            cpu_usage_percent=initial_cpu,
            cache_hit_rate=0,
            error_count=1
        )
        
        raise

# API Endpoints
@app.post("/performance/profiles")
async def create_performance_profile(name: str, endpoint: str, method: str,
                                   baseline_metrics: Dict[str, float]):
    """Create performance profile"""
    profile_id = optimizer.create_performance_profile(name, endpoint, method, baseline_metrics)
    return {"profile_id": profile_id, "message": "Performance profile created"}

@app.get("/performance/profiles")
async def list_performance_profiles():
    """List all performance profiles"""
    return {"profiles": [profile.dict() for profile in optimizer.profiles.values()]}

@app.post("/performance/profiles/{profile_id}/optimize")
async def optimize_profile(profile_id: str):
    """Apply optimizations to performance profile"""
    profile = optimizer.apply_optimizations(profile_id)
    return profile.dict()

@app.post("/performance/rules")
async def create_optimization_rule(name: str, optimization_type: OptimizationType,
                                condition: str, action: str, impact_level: OptimizationLevel,
                                estimated_improvement: float):
    """Create optimization rule"""
    rule_id = optimizer.create_optimization_rule(
        name, optimization_type, condition, action, impact_level, estimated_improvement
    )
    return {"rule_id": rule_id, "message": "Optimization rule created"}

@app.get("/performance/rules")
async def list_optimization_rules():
    """List all optimization rules"""
    return {"rules": [rule.dict() for rule in optimizer.rules.values()]}

@app.get("/performance/summary")
async def get_performance_summary(endpoint: str = None):
    """Get performance summary"""
    return optimizer.get_performance_summary(endpoint)

@app.get("/performance/recommendations")
async def get_optimization_recommendations(endpoint: str):
    """Get optimization recommendations"""
    return {"recommendations": optimizer.get_optimization_recommendations(endpoint)}

@app.get("/performance/reports")
async def list_performance_reports(limit: int = 100):
    """List performance reports"""
    reports = list(optimizer.reports.values())
    return {"reports": reports[-limit:], "total": len(reports)}

# Demo endpoints
@app.post("/demo/benchmark-endpoint")
async def benchmark_endpoint():
    """Simulate endpoint benchmarking"""
    endpoint = "/api/users"
    
    # Simulate baseline metrics
    baseline_metrics = {
        "response_time_ms": 1500,
        "memory_usage_mb": 120,
        "cpu_usage_percent": 65,
        "cache_hit_rate": 45,
        "throughput": 50
    }
    
    # Create profile
    profile_id = optimizer.create_performance_profile(
        "Users API Benchmark",
        endpoint,
        "GET",
        baseline_metrics
    )
    
    # Apply optimizations
    optimized_profile = optimizer.apply_optimizations(profile_id)
    
    return {
        "message": "Endpoint benchmarking completed",
        "profile_id": profile_id,
        "baseline_metrics": baseline_metrics,
        "optimized_metrics": optimized_profile.optimized_metrics,
        "improvements": optimized_profile.improvements,
        "optimizations_applied": optimized_profile.optimizations_applied
    }

@app.post("/demo/load-test-simulation")
async def simulate_load_test():
    """Simulate load testing"""
    endpoint = "/api/products"
    
    # Simulate multiple requests
    request_counts = [10, 50, 100, 500, 1000]
    
    results = []
    
    for request_count in request_counts:
        # Simulate load test
        start_time = time.time()
        
        for i in range(request_count):
            # Simulate request processing
            await asyncio.sleep(0.001)
            
            # Record performance
            response_time = random.uniform(100, 2000)
            memory_usage = random.uniform(50, 200)
            cpu_usage = random.uniform(30, 80)
            cache_hit_rate = random.uniform(60, 95)
            
            optimizer.record_performance_report(
                endpoint=endpoint,
                response_time_ms=response_time,
                memory_usage_mb=memory_usage,
                cpu_usage_percent=cpu_usage,
                cache_hit_rate=cache_hit_rate
            )
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Get summary
        summary = optimizer.get_performance_summary(endpoint)
        
        results.append({
            "request_count": request_count,
            "total_time_seconds": total_time,
            "requests_per_second": request_count / total_time,
            "average_response_time": summary.get("average_response_time_ms"),
            "performance_score": summary.get("performance_score")
        })
    
    return {
        "message": "Load test simulation completed",
        "endpoint": endpoint,
        "results": results
    }

@app.post("/demo/optimization-workflow")
async def optimization_workflow_demo():
    """Demonstrate complete optimization workflow"""
    
    # Step 1: Create performance profile
    profile_id = await benchmark_endpoint()
    
    # Step 2: Get recommendations
    profile = optimizer.profiles[profile_id]
    recommendations = optimizer.get_optimization_recommendations(profile.endpoint)
    
    # Step 3: Apply optimizations
    optimized_profile = optimizer.apply_optimizations(profile_id)
    
    # Step 4: Generate report
    summary = optimizer.get_performance_summary(profile.endpoint)
    
    return {
        "message": "Optimization workflow completed",
        "steps": {
            "1_benchmark": {
                "profile_id": profile_id,
                "baseline_metrics": profile.baseline_metrics
            },
            "2_recommendations": {
                "count": len(recommendations),
                "recommendations": recommendations
            },
            "3_optimizations": {
                "optimizations_applied": optimized_profile.optimizations_applied,
                "improvements": optimized_profile.improvements
            },
            "4_results": {
                "performance_summary": summary,
                "overall_improvement": optimized_profile.improvements
            }
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Performance Optimization",
        "optimization_types": [t.value for t in OptimizationType],
        "performance_metrics": [m.value for m in PerformanceMetric],
        "optimization_levels": [l.value for l in OptimizationLevel],
        "endpoints": {
            "profiles": {
                "create": "POST /performance/profiles",
                "list": "GET /performance/profiles",
                "optimize": "POST /performance/profiles/{profile_id}/optimize"
            },
            "rules": {
                "create": "POST /performance/rules",
                "list": "GET /performance/rules"
            },
            "monitoring": {
                "summary": "GET /performance/summary",
                "recommendations": "GET /performance/recommendations",
                "reports": "GET /performance/reports"
            }
        },
        "demo": {
            "benchmark": "/demo/benchmark-endpoint",
            "load_test": "/demo/load-test-simulation",
            "workflow": "/demo/optimization-workflow"
        },
        "features": [
            "Performance profiling",
            "Automated optimization",
            "Real-time monitoring",
            "Performance scoring",
            "Optimization recommendations",
            "Load testing simulation",
            "Resource usage tracking"
        ],
        "optimization_techniques": {
            "database": "Query optimization, indexing, connection pooling",
            "caching": "Response caching, query result caching",
            "compression": "Gzip compression, data compression",
            "lazy_loading": "On-demand data loading",
            "batching": "Batch processing operations",
            "async_processing": "Asynchronous request handling"
        },
        "performance_metrics": {
            "response_time": "Time to process requests",
            "throughput": "Requests per second",
            "memory_usage": "Memory consumption",
            "cpu_usage": "Processor utilization",
            "error_rate": "Error frequency",
            "cache_hit_rate": "Cache effectiveness"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
