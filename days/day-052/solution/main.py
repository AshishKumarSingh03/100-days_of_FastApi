"""
Day 052 Solution: Advanced API Rate Limiting
Demonstrates sophisticated rate limiting strategies and throttling mechanisms.
"""

from fastapi import FastAPI, HTTPException, Request, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import time

app = FastAPI(
    title="Advanced API Rate Limiting",
    description="Sophisticated rate limiting strategies and throttling mechanisms demonstration",
    version="1.0.0"
)

# Enums
class RateLimitAlgorithm(str, Enum):
    FIXED_WINDOW = "fixed_window"
    SLIDING_WINDOW = "sliding_window"
    TOKEN_BUCKET = "token_bucket"
    LEAKY_BUCKET = "leaky_bucket"
    SLIDING_WINDOW_LOG = "sliding_window_log"

class RateLimitScope(str, Enum):
    GLOBAL = "global"
    IP = "ip"
    USER = "user"
    ENDPOINT = "endpoint"
    API_KEY = "api_key"

class RateLimitAction(str, Enum):
    REJECT = "reject"
    THROTTLE = "throttle"
    QUEUE = "queue"
    WARN = "warn"

# Models
class RateLimit(BaseModel):
    id: str
    name: str
    algorithm: RateLimitAlgorithm
    scope: RateLimitScope
    limit: int
    window_seconds: int
    action: RateLimitAction = RateLimitAction.REJECT
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class RateLimitRequest(BaseModel):
    identifier: str  # IP, user ID, API key, etc.
    endpoint: str
    timestamp: datetime = Field(default_factory=datetime.now)

class RateLimitResponse(BaseModel):
    allowed: bool
    remaining_requests: int
    reset_time: datetime
    retry_after: Optional[int] = None
    limit_exceeded: bool = False
    current_usage: int

class RateLimitViolation(BaseModel):
    id: str
    rate_limit_id: str
    identifier: str
    endpoint: str
    timestamp: datetime = Field(default_factory=datetime.now)
    action_taken: RateLimitAction
    details: Dict[str, Any] = {}

# Rate Limiting Algorithms
class FixedWindowCounter:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self.counters = {}
    
    def is_allowed(self, identifier: str) -> RateLimitResponse:
        """Check if request is allowed using fixed window algorithm"""
        now = datetime.now()
        window_start = now.replace(microsecond=0, second=(now.second // self.window_seconds) * self.window_seconds)
        
        key = f"{identifier}:{window_start.timestamp()}"
        
        if key not in self.counters:
            self.counters[key] = 0
        
        self.counters[key] += 1
        
        current_usage = self.counters[key]
        remaining = max(0, self.limit - current_usage)
        reset_time = window_start + timedelta(seconds=self.window_seconds)
        
        allowed = current_usage <= self.limit
        
        return RateLimitResponse(
            allowed=allowed,
            remaining_requests=remaining,
            reset_time=reset_time,
            retry_after=self.window_seconds if not allowed else None,
            limit_exceeded=not allowed,
            current_usage=current_usage
        )

class SlidingWindowCounter:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self.requests = {}  # identifier -> list of timestamps
    
    def is_allowed(self, identifier: str) -> RateLimitResponse:
        """Check if request is allowed using sliding window algorithm"""
        now = datetime.now()
        window_start = now - timedelta(seconds=self.window_seconds)
        
        if identifier not in self.requests:
            self.requests[identifier] = []
        
        # Remove old requests outside the window
        self.requests[identifier] = [
            req_time for req_time in self.requests[identifier]
            if req_time > window_start
        ]
        
        current_usage = len(self.requests[identifier])
        allowed = current_usage < self.limit
        
        if allowed:
            self.requests[identifier].append(now)
        
        remaining = max(0, self.limit - current_usage)
        reset_time = now + timedelta(seconds=self.window_seconds)
        
        return RateLimitResponse(
            allowed=allowed,
            remaining_requests=remaining,
            reset_time=reset_time,
            retry_after=self.window_seconds if not allowed else None,
            limit_exceeded=not allowed,
            current_usage=current_usage
        )

class TokenBucket:
    def __init__(self, limit: int, refill_rate: float, window_seconds: int):
        self.limit = limit
        self.refill_rate = refill_rate  # tokens per second
        self.window_seconds = window_seconds
        self.buckets = {}  # identifier -> {tokens, last_refill}
    
    def is_allowed(self, identifier: str) -> RateLimitResponse:
        """Check if request is allowed using token bucket algorithm"""
        now = time.time()
        
        if identifier not in self.buckets:
            self.buckets[identifier] = {
                "tokens": self.limit,
                "last_refill": now
            }
        
        bucket = self.buckets[identifier]
        
        # Refill tokens
        time_passed = now - bucket["last_refill"]
        tokens_to_add = time_passed * self.refill_rate
        bucket["tokens"] = min(self.limit, bucket["tokens"] + tokens_to_add)
        bucket["last_refill"] = now
        
        # Check if token available
        if bucket["tokens"] >= 1:
            bucket["tokens"] -= 1
            allowed = True
            retry_after = None
        else:
            allowed = False
            # Calculate time to next token
            retry_after = int(1 / self.refill_rate)
        
        current_usage = self.limit - bucket["tokens"]
        remaining = int(bucket["tokens"])
        reset_time = datetime.now() + timedelta(seconds=retry_after or self.window_seconds)
        
        return RateLimitResponse(
            allowed=allowed,
            remaining_requests=remaining,
            reset_time=reset_time,
            retry_after=retry_after,
            limit_exceeded=not allowed,
            current_usage=current_usage
        )

class LeakyBucket:
    def __init__(self, limit: int, leak_rate: float, window_seconds: int):
        self.limit = limit
        self.leak_rate = leak_rate  # requests per second
        self.window_seconds = window_seconds
        self.buckets = {}  # identifier -> {queue_size, last_leak}
    
    def is_allowed(self, identifier: str) -> RateLimitResponse:
        """Check if request is allowed using leaky bucket algorithm"""
        now = time.time()
        
        if identifier not in self.buckets:
            self.buckets[identifier] = {
                "queue_size": 0,
                "last_leak": now
            }
        
        bucket = self.buckets[identifier]
        
        # Leak requests
        time_passed = now - bucket["last_leak"]
        leaked_requests = time_passed * self.leak_rate
        bucket["queue_size"] = max(0, bucket["queue_size"] - leaked_requests)
        bucket["last_leak"] = now
        
        # Check if bucket has space
        if bucket["queue_size"] < self.limit:
            bucket["queue_size"] += 1
            allowed = True
            retry_after = None
        else:
            allowed = False
            # Calculate time for next leak
            retry_after = int(1 / self.leak_rate)
        
        current_usage = bucket["queue_size"]
        remaining = max(0, self.limit - current_usage)
        reset_time = datetime.now() + timedelta(seconds=retry_after or self.window_seconds)
        
        return RateLimitResponse(
            allowed=allowed,
            remaining_requests=remaining,
            reset_time=reset_time,
            retry_after=retry_after,
            limit_exceeded=not allowed,
            current_usage=current_usage
        )

class SlidingWindowLog:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self.logs = {}  # identifier -> list of timestamps
    
    def is_allowed(self, identifier: str) -> RateLimitResponse:
        """Check if request is allowed using sliding window log algorithm"""
        now = datetime.now()
        window_start = now - timedelta(seconds=self.window_seconds)
        
        if identifier not in self.logs:
            self.logs[identifier] = []
        
        # Remove old entries
        self.logs[identifier] = [
            req_time for req_time in self.logs[identifier]
            if req_time > window_start
        ]
        
        current_usage = len(self.logs[identifier])
        allowed = current_usage < self.limit
        
        if allowed:
            self.logs[identifier].append(now)
        
        remaining = max(0, self.limit - current_usage)
        reset_time = now + timedelta(seconds=self.window_seconds)
        
        return RateLimitResponse(
            allowed=allowed,
            remaining_requests=remaining,
            reset_time=reset_time,
            retry_after=self.window_seconds if not allowed else None,
            limit_exceeded=not allowed,
            current_usage=current_usage
        )

# Rate Limit Manager
class RateLimitManager:
    def __init__(self):
        self.rate_limits = {}
        self.violations = []
        self.algorithms = {
            RateLimitAlgorithm.FIXED_WINDOW: FixedWindowCounter,
            RateLimitAlgorithm.SLIDING_WINDOW: SlidingWindowCounter,
            RateLimitAlgorithm.TOKEN_BUCKET: TokenBucket,
            RateLimitAlgorithm.LEAKY_BUCKET: LeakyBucket,
            RateLimitAlgorithm.SLIDING_WINDOW_LOG: SlidingWindowLog
        }
        self.instances = {}  # rate_limit_id -> algorithm instance
        self.next_limit_id = 1
    
    def create_rate_limit(self, name: str, algorithm: RateLimitAlgorithm, scope: RateLimitScope,
                         limit: int, window_seconds: int, action: RateLimitAction = RateLimitAction.REJECT) -> str:
        """Create a new rate limit rule"""
        limit_id = f"limit_{self.next_limit_id:06d}"
        self.next_limit_id += 1
        
        rate_limit = RateLimit(
            id=limit_id,
            name=name,
            algorithm=algorithm,
            scope=scope,
            limit=limit,
            window_seconds=window_seconds,
            action=action
        )
        
        self.rate_limits[limit_id] = rate_limit
        
        # Create algorithm instance
        if algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
            refill_rate = limit / window_seconds
            instance = self.algorithms[algorithm](limit, refill_rate, window_seconds)
        elif algorithm == RateLimitAlgorithm.LEAKY_BUCKET:
            leak_rate = limit / window_seconds
            instance = self.algorithms[algorithm](limit, leak_rate, window_seconds)
        else:
            instance = self.algorithms[algorithm](limit, window_seconds)
        
        self.instances[limit_id] = instance
        
        return limit_id
    
    def check_rate_limit(self, request: RateLimitRequest) -> Dict[str, Any]:
        """Check rate limits for a request"""
        results = {}
        
        for limit_id, rate_limit in self.rate_limits.items():
            if not rate_limit.is_active:
                continue
            
            # Get identifier based on scope
            identifier = self._get_identifier(request, rate_limit.scope)
            
            if identifier:
                response = self.instances[limit_id].is_allowed(identifier)
                
                results[limit_id] = {
                    "rate_limit": rate_limit.dict(),
                    "response": response.dict(),
                    "identifier": identifier
                }
                
                # Handle violations
                if response.limit_exceeded:
                    self._handle_violation(rate_limit, identifier, request.endpoint, response)
        
        return results
    
    def _get_identifier(self, request: RateLimitRequest, scope: RateLimitScope) -> Optional[str]:
        """Get identifier based on scope"""
        if scope == RateLimitScope.GLOBAL:
            return "global"
        elif scope == RateLimitScope.IP:
            return request.identifier
        elif scope == RateLimitScope.USER:
            return f"user:{request.identifier}"
        elif scope == RateLimitScope.ENDPOINT:
            return f"endpoint:{request.endpoint}"
        elif scope == RateLimitScope.API_KEY:
            return f"apikey:{request.identifier}"
        
        return None
    
    def _handle_violation(self, rate_limit: RateLimit, identifier: str, endpoint: str, response: RateLimitResponse):
        """Handle rate limit violation"""
        violation = RateLimitViolation(
            rate_limit_id=rate_limit.id,
            identifier=identifier,
            endpoint=endpoint,
            action_taken=rate_limit.action,
            details={
                "limit": rate_limit.limit,
                "window_seconds": rate_limit.window_seconds,
                "current_usage": response.current_usage
            }
        )
        
        self.violations.append(violation)
    
    def get_violations(self, limit_id: str = None, identifier: str = None) -> List[RateLimitViolation]:
        """Get rate limit violations"""
        violations = self.violations
        
        if limit_id:
            violations = [v for v in violations if v.rate_limit_id == limit_id]
        
        if identifier:
            violations = [v for v in violations if v.identifier == identifier]
        
        return violations
    
    def get_stats(self) -> Dict[str, Any]:
        """Get rate limiting statistics"""
        total_violations = len(self.violations)
        violations_by_scope = {}
        violations_by_algorithm = {}
        
        for violation in self.violations:
            rate_limit = self.rate_limits.get(violation.rate_limit_id)
            if rate_limit:
                # By scope
                scope = rate_limit.scope.value
                violations_by_scope[scope] = violations_by_scope.get(scope, 0) + 1
                
                # By algorithm
                algorithm = rate_limit.algorithm.value
                violations_by_algorithm[algorithm] = violations_by_algorithm.get(algorithm, 0) + 1
        
        return {
            "total_rate_limits": len(self.rate_limits),
            "active_rate_limits": len([rl for rl in self.rate_limits.values() if rl.is_active]),
            "total_violations": total_violations,
            "violations_by_scope": violations_by_scope,
            "violations_by_algorithm": violations_by_algorithm,
            "most_violated_limits": self._get_most_violated_limits()
        }
    
    def _get_most_violated_limits(self) -> List[Dict[str, Any]]:
        """Get most frequently violated rate limits"""
        violation_counts = {}
        
        for violation in self.violations:
            rate_limit = self.rate_limits.get(violation.rate_limit_id)
            if rate_limit:
                violation_counts[rate_limit.id] = violation_counts.get(rate_limit.id, 0) + 1
        
        # Sort by violation count
        sorted_limits = sorted(
            violation_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        result = []
        for limit_id, count in sorted_limits:
            rate_limit = self.rate_limits.get(limit_id)
            if rate_limit:
                result.append({
                    "rate_limit": rate_limit.dict(),
                    "violation_count": count
                })
        
        return result

# Initialize rate limit manager
rate_limit_manager = RateLimitManager()

# Create default rate limits
rate_limit_manager.create_rate_limit(
    "Global API Limit",
    RateLimitAlgorithm.SLIDING_WINDOW,
    RateLimitScope.GLOBAL,
    limit=1000,
    window_seconds=60
)

rate_limit_manager.create_rate_limit(
    "IP-based Limit",
    RateLimitAlgorithm.TOKEN_BUCKET,
    RateLimitScope.IP,
    limit=100,
    window_seconds=60
)

rate_limit_manager.create_rate_limit(
    "Endpoint-specific Limit",
    RateLimitAlgorithm.FIXED_WINDOW,
    RateLimitScope.ENDPOINT,
    limit=50,
    window_seconds=60
)

# Middleware for rate limiting
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Rate limiting middleware"""
    
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"
    
    # Get user ID (if authenticated)
    user_id = getattr(request.state, "user_id", None)
    
    # Get API key (if present)
    api_key = request.headers.get("X-API-Key")
    
    # Create rate limit request
    rate_limit_request = RateLimitRequest(
        identifier=user_id or client_ip,
        endpoint=request.url.path
    )
    
    # Check rate limits
    results = rate_limit_manager.check_rate_limit(rate_limit_request)
    
    # Check if any limit was exceeded
    for limit_id, result in results.items():
        response = result["response"]
        rate_limit = result["rate_limit"]
        
        if response["limit_exceeded"]:
            if rate_limit["action"] == RateLimitAction.REJECT:
                from fastapi import status
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Rate limit exceeded",
                    headers={
                        "X-RateLimit-Limit": str(rate_limit["limit"]),
                        "X-RateLimit-Remaining": str(response["remaining_requests"]),
                        "X-RateLimit-Reset": str(int(response["reset_time"].timestamp())),
                        "Retry-After": str(response["retry_after"] or 60)
                    }
                )
    
    # Add rate limit headers
    response = await call_next(request)
    
    # Add headers from the most restrictive limit
    if results:
        most_restrictive = min(results.values(), key=lambda x: x["response"]["remaining_requests"])
        response.headers["X-RateLimit-Limit"] = str(most_restrictive["rate_limit"]["limit"])
        response.headers["X-RateLimit-Remaining"] = str(most_restrictive["response"]["remaining_requests"])
        response.headers["X-RateLimit-Reset"] = str(int(most_restrictive["response"]["reset_time"].timestamp()))
    
    return response

# API Endpoints
@app.post("/rate-limits")
async def create_rate_limit(name: str, algorithm: RateLimitAlgorithm, scope: RateLimitScope,
                          limit: int, window_seconds: int, action: RateLimitAction = RateLimitAction.REJECT):
    """Create a new rate limit"""
    limit_id = rate_limit_manager.create_rate_limit(name, algorithm, scope, limit, window_seconds, action)
    return {"rate_limit_id": limit_id, "message": "Rate limit created successfully"}

@app.get("/rate-limits")
async def list_rate_limits():
    """List all rate limits"""
    return {"rate_limits": [limit.dict() for limit in rate_limit_manager.rate_limits.values()]}

@app.get("/rate-limits/{limit_id}")
async def get_rate_limit(limit_id: str):
    """Get specific rate limit"""
    rate_limit = rate_limit_manager.rate_limits.get(limit_id)
    if not rate_limit:
        raise HTTPException(status_code=404, detail="Rate limit not found")
    
    return rate_limit.dict()

@app.post("/rate-limits/{limit_id}/test")
async def test_rate_limit(limit_id: str, identifier: str, endpoint: str = "/test"):
    """Test a specific rate limit"""
    rate_limit = rate_limit_manager.rate_limits.get(limit_id)
    if not rate_limit:
        raise HTTPException(status_code=404, detail="Rate limit not found")
    
    request = RateLimitRequest(identifier=identifier, endpoint=endpoint)
    
    # Test multiple requests
    results = []
    for i in range(rate_limit.limit + 5):  # Test beyond the limit
        result = rate_limit_manager.instances[limit_id].is_allowed(identifier)
        results.append({
            "request_number": i + 1,
            "allowed": result.allowed,
            "remaining": result.remaining_requests,
            "current_usage": result.current_usage
        })
    
    return {
        "rate_limit": rate_limit.dict(),
        "test_results": results,
        "summary": {
            "total_requests": len(results),
            "allowed_requests": len([r for r in results if r["allowed"]]),
            "blocked_requests": len([r for r in results if not r["allowed"]])
        }
    }

@app.get("/violations")
async def get_violations(limit_id: str = None, identifier: str = None):
    """Get rate limit violations"""
    violations = rate_limit_manager.get_violations(limit_id, identifier)
    return {"violations": [v.dict() for v in violations]}

@app.get("/stats")
async def get_rate_limit_stats():
    """Get rate limiting statistics"""
    return rate_limit_manager.get_stats()

# Demo endpoints
@app.post("/demo/test-algorithms")
async def test_rate_limit_algorithms():
    """Test different rate limiting algorithms"""
    
    algorithms = [
        {"name": "Fixed Window", "algorithm": RateLimitAlgorithm.FIXED_WINDOW},
        {"name": "Sliding Window", "algorithm": RateLimitAlgorithm.SLIDING_WINDOW},
        {"name": "Token Bucket", "algorithm": RateLimitAlgorithm.TOKEN_BUCKET},
        {"name": "Leaky Bucket", "algorithm": RateLimitAlgorithm.LEAKY_BUCKET},
        {"name": "Sliding Window Log", "algorithm": RateLimitAlgorithm.SLIDING_WINDOW_LOG}
    ]
    
    test_results = {}
    
    for algo in algorithms:
        # Create test rate limit
        limit_id = rate_limit_manager.create_rate_limit(
            f"Test {algo['name']}",
            algo["algorithm"],
            RateLimitScope.IP,
            limit=10,
            window_seconds=60
        )
        
        # Test with burst requests
        results = []
        for i in range(15):  # Test beyond limit
            result = rate_limit_manager.instances[limit_id].is_allowed("test_ip")
            results.append({
                "request": i + 1,
                "allowed": result.allowed,
                "remaining": result.remaining_requests
            })
        
        test_results[algo["name"]] = {
            "limit_id": limit_id,
            "results": results,
            "allowed_count": len([r for r in results if r["allowed"]]),
            "blocked_count": len([r for r in results if not r["allowed"]])
        }
    
    return {
        "message": "Rate limiting algorithms test completed",
        "results": test_results
    }

@app.post("/demo/simulate-traffic")
async def simulate_traffic():
    """Simulate realistic traffic patterns"""
    
    # Create different rate limits for testing
    global_limit = rate_limit_manager.create_rate_limit(
        "Global Traffic",
        RateLimitAlgorithm.TOKEN_BUCKET,
        RateLimitScope.GLOBAL,
        limit=100,
        window_seconds=60
    )
    
    ip_limit = rate_limit_manager.create_rate_limit(
        "IP Traffic",
        RateLimitAlgorithm.SLIDING_WINDOW,
        RateLimitScope.IP,
        limit=20,
        window_seconds=60
    )
    
    # Simulate traffic from multiple IPs
    ips = [f"192.168.1.{i}" for i in range(1, 11)]
    endpoints = ["/api/users", "/api/orders", "/api/products", "/api/search"]
    
    traffic_results = []
    
    for ip in ips:
        for endpoint in endpoints:
            # Simulate multiple requests from each IP to each endpoint
            for i in range(5):
                request = RateLimitRequest(identifier=ip, endpoint=endpoint)
                results = rate_limit_manager.check_rate_limit(request)
                
                traffic_results.append({
                    "ip": ip,
                    "endpoint": endpoint,
                    "request_number": i + 1,
                    "allowed": any(r["response"]["allowed"] for r in results.values()),
                    "violations": len([r for r in results.values() if r["response"]["limit_exceeded"]])
                })
    
    stats = rate_limit_manager.get_stats()
    
    return {
        "message": "Traffic simulation completed",
        "simulation_summary": {
            "total_requests": len(traffic_results),
            "allowed_requests": len([r for r in traffic_results if r["allowed"]]),
            "blocked_requests": len([r for r in traffic_results if not r["allowed"]]),
            "unique_ips": len(ips),
            "endpoints_tested": len(endpoints)
        },
        "rate_limit_stats": stats,
        "sample_results": traffic_results[:10]  # Show first 10 results
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Rate Limiting",
        "algorithms": [algo.value for algo in RateLimitAlgorithm],
        "scopes": [scope.value for scope in RateLimitScope],
        "actions": [action.value for action in RateLimitAction],
        "endpoints": {
            "rate_limits": {
                "create": "POST /rate-limits",
                "list": "GET /rate-limits",
                "get": "GET /rate-limits/{limit_id}",
                "test": "POST /rate-limits/{limit_id}/test"
            },
            "violations": {
                "list": "GET /violations"
            },
            "stats": {
                "get": "GET /stats"
            }
        },
        "demo": {
            "test_algorithms": "/demo/test-algorithms",
            "simulate_traffic": "/demo/simulate-traffic"
        },
        "features": [
            "Multiple rate limiting algorithms",
            "Flexible scopes (IP, user, global, endpoint)",
            "Different actions (reject, throttle, queue)",
            "Violation tracking and statistics",
            "Real-time monitoring",
            "Burst handling",
            "Sliding window precision"
        ],
        "algorithms_explained": {
            "fixed_window": "Simple counter that resets at fixed intervals",
            "sliding_window": "Counts requests within a sliding time window",
            "token_bucket": "Uses tokens that refill at a constant rate",
            "leaky_bucket": "Processes requests at a constant rate",
            "sliding_window_log": "Stores request timestamps for precision"
        },
        "use_cases": {
            "api_protection": "Protect against abuse and DDoS",
            "fair_usage": "Ensure fair resource allocation",
            "cost_control": "Control API usage costs",
            "performance": "Maintain system performance"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
