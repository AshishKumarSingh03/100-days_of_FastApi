"""
Day 025 Solution: Rate Limiting & API Throttling
Demonstrates rate limiting strategies and API throttling.
"""

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import time
from collections import defaultdict, deque

app = FastAPI(
    title="Rate Limiting & API Throttling",
    description="Advanced rate limiting and API throttling system",
    version="1.0.0"
)

# Enums
class RateLimitType(str, Enum):
    FIXED_WINDOW = "fixed_window"
    SLIDING_WINDOW = "sliding_window"
    TOKEN_BUCKET = "token_bucket"
    LEAKY_BUCKET = "leaky_bucket"

class LimitScope(str, Enum):
    GLOBAL = "global"
    IP = "ip"
    USER = "user"
    ENDPOINT = "endpoint"

# Models
class RateLimitConfig(BaseModel):
    requests_per_window: int = 100
    window_seconds: int = 3600
    limit_type: RateLimitType = RateLimitType.SLIDING_WINDOW
    scope: LimitScope = LimitScope.IP

class RateLimitStatus(BaseModel):
    allowed: bool
    remaining: int
    reset_time: datetime
    retry_after: Optional[int] = None
    limit_type: RateLimitType
    scope: str

class UsageStats(BaseModel):
    total_requests: int
    blocked_requests: int
    current_rate: float
    peak_rate: float
    window_start: datetime

# Rate Limiting Algorithms
class FixedWindowRateLimiter:
    def __init__(self, requests: int, window_seconds: int):
        self.requests = requests
        self.window_seconds = window_seconds
        self.counters = defaultdict(int)
        self.window_starts = defaultdict(time.time)
    
    def is_allowed(self, key: str) -> tuple[bool, dict]:
        now = time.time()
        window_start = self.window_starts[key]
        
        # Reset window if expired
        if now - window_start >= self.window_seconds:
            self.counters[key] = 0
            self.window_starts[key] = now
        
        # Check limit
        if self.counters[key] >= self.requests:
            retry_after = int(self.window_seconds - (now - window_start))
            return False, {"retry_after": retry_after}
        
        self.counters[key] += 1
        return True, {"remaining": self.requests - self.counters[key]}

class SlidingWindowRateLimiter:
    def __init__(self, requests: int, window_seconds: int):
        self.requests = requests
        self.window_seconds = window_seconds
        self.requests_log = defaultdict(deque)
    
    def is_allowed(self, key: str) -> tuple[bool, dict]:
        now = time.time()
        log = self.requests_log[key]
        
        # Remove old requests outside window
        while log and log[0] <= now - self.window_seconds:
            log.popleft()
        
        # Check limit
        if len(log) >= self.requests:
            oldest_request = log[0]
            retry_after = int(self.window_seconds - (now - oldest_request))
            return False, {"retry_after": retry_after}
        
        # Add current request
        log.append(now)
        return True, {"remaining": self.requests - len(log)}

class TokenBucketRateLimiter:
    def __init__(self, requests: int, window_seconds: int):
        self.requests = requests
        self.window_seconds = window_seconds
        self.refill_rate = requests / window_seconds
        self.buckets = defaultdict(lambda: {"tokens": requests, "last_refill": time.time()})
    
    def is_allowed(self, key: str) -> tuple[bool, dict]:
        now = time.time()
        bucket = self.buckets[key]
        
        # Refill tokens
        time_passed = now - bucket["last_refill"]
        tokens_to_add = time_passed * self.refill_rate
        bucket["tokens"] = min(self.requests, bucket["tokens"] + tokens_to_add)
        bucket["last_refill"] = now
        
        # Check if token available
        if bucket["tokens"] >= 1:
            bucket["tokens"] -= 1
            return True, {"remaining": int(bucket["tokens"])}
        
        # Calculate retry after
        retry_after = int((1 - bucket["tokens"]) / self.refill_rate)
        return False, {"retry_after": retry_after}

class LeakyBucketRateLimiter:
    def __init__(self, requests: int, window_seconds: int):
        self.requests = requests
        self.window_seconds = window_seconds
        self.leak_rate = requests / window_seconds
        self.buckets = defaultdict(lambda: {"volume": 0.0, "last_leak": time.time()})
    
    def is_allowed(self, key: str) -> tuple[bool, dict]:
        now = time.time()
        bucket = self.buckets[key]
        
        # Leak bucket
        time_passed = now - bucket["last_leak"]
        leaked = time_passed * self.leak_rate
        bucket["volume"] = max(0, bucket["volume"] - leaked)
        bucket["last_leak"] = now
        
        # Check if bucket has space
        if bucket["volume"] < 1.0:
            bucket["volume"] += 1.0
            return True, {"remaining": int((1.0 - bucket["volume"]) * self.requests)}
        
        # Calculate retry after
        retry_after = int((bucket["volume"] - 1.0) / self.leak_rate)
        return False, {"retry_after": retry_after}

# Rate Limiter Manager
class RateLimiterManager:
    def __init__(self):
        self.limiters = {}
        self.stats = defaultdict(lambda: {
            "total_requests": 0,
            "blocked_requests": 0,
            "peak_rate": 0.0,
            "window_start": time.time()
        })
    
    def create_limiter(self, config: RateLimitConfig) -> str:
        """Create rate limiter with specific config"""
        limiter_id = f"limiter_{len(self.limiters)}"
        
        if config.limit_type == RateLimitType.FIXED_WINDOW:
            limiter = FixedWindowRateLimiter(config.requests_per_window, config.window_seconds)
        elif config.limit_type == RateLimitType.SLIDING_WINDOW:
            limiter = SlidingWindowRateLimiter(config.requests_per_window, config.window_seconds)
        elif config.limit_type == RateLimitType.TOKEN_BUCKET:
            limiter = TokenBucketRateLimiter(config.requests_per_window, config.window_seconds)
        elif config.limit_type == RateLimitType.LEAKY_BUCKET:
            limiter = LeakyBucketRateLimiter(config.requests_per_window, config.window_seconds)
        else:
            raise ValueError(f"Unknown limit type: {config.limit_type}")
        
        self.limiters[limiter_id] = {
            "limiter": limiter,
            "config": config
        }
        
        return limiter_id
    
    def check_rate_limit(self, limiter_id: str, key: str) -> RateLimitStatus:
        """Check if request is allowed"""
        if limiter_id not in self.limiters:
            raise ValueError("Limiter not found")
        
        limiter_data = self.limiters[limiter_id]
        limiter = limiter_data["limiter"]
        config = limiter_data["config"]
        
        # Update stats
        self.stats[limiter_id]["total_requests"] += 1
        
        # Check limit
        allowed, result = limiter.is_allowed(key)
        
        if not allowed:
            self.stats[limiter_id]["blocked_requests"] += 1
        
        # Calculate reset time
        reset_time = datetime.now() + timedelta(seconds=config.window_seconds)
        
        return RateLimitStatus(
            allowed=allowed,
            remaining=result.get("remaining", 0),
            reset_time=reset_time,
            retry_after=result.get("retry_after"),
            limit_type=config.limit_type,
            scope=config.scope.value
        )
    
    def get_stats(self, limiter_id: str) -> UsageStats:
        """Get usage statistics"""
        if limiter_id not in self.stats:
            raise ValueError("Limiter not found")
        
        stats = self.stats[limiter_id]
        now = time.time()
        window_duration = now - stats["window_start"]
        
        current_rate = stats["total_requests"] / window_duration if window_duration > 0 else 0
        
        return UsageStats(
            total_requests=stats["total_requests"],
            blocked_requests=stats["blocked_requests"],
            current_rate=current_rate,
            peak_rate=stats["peak_rate"],
            window_start=datetime.fromtimestamp(stats["window_start"])
        )

# Initialize rate limiter manager
rate_limiter_manager = RateLimiterManager()

# Create default limiters
default_limiter = rate_limiter_manager.create_limiter(RateLimitConfig(
    requests_per_window=100,
    window_seconds=3600,
    limit_type=RateLimitType.SLIDING_WINDOW,
    scope=LimitScope.IP
))

strict_limiter = rate_limiter_manager.create_limiter(RateLimitConfig(
    requests_per_window=10,
    window_seconds=60,
    limit_type=RateLimitType.TOKEN_BUCKET,
    scope=LimitScope.USER
))

# Dependency for rate limiting
async def rate_limit(request: Request, limiter_id: str = default_limiter):
    """Rate limiting dependency"""
    # Get key based on limiter scope
    limiter_config = rate_limiter_manager.limiters[limiter_id]["config"]
    
    if limiter_config.scope == LimitScope.IP:
        key = request.client.host
    elif limiter_config.scope == LimitScope.USER:
        # In real implementation, get user ID from auth
        key = request.headers.get("X-User-ID", "anonymous")
    elif limiter_config.scope == LimitScope.ENDPOINT:
        key = f"{request.client.host}:{request.url.path}"
    else:  # GLOBAL
        key = "global"
    
    # Check rate limit
    status = rate_limiter_manager.check_rate_limit(limiter_id, key)
    
    if not status.allowed:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(status.retry_after)} if status.retry_after else {}
        )
    
    return status

# API Endpoints
@app.get("/api/test")
async def test_endpoint(request: Request, limit_status: RateLimitStatus = Depends(rate_limit)):
    """Test endpoint with rate limiting"""
    return {
        "message": "Request successful",
        "rate_limit": {
            "allowed": limit_status.allowed,
            "remaining": limit_status.remaining,
            "reset_time": limit_status.reset_time
        }
    }

@app.get("/api/strict")
async def strict_endpoint(request: Request, limit_status: RateLimitStatus = Depends(lambda r: rate_limit(r, strict_limiter))):
    """Strict rate limited endpoint"""
    return {
        "message": "Strict endpoint accessed",
        "rate_limit": {
            "allowed": limit_status.allowed,
            "remaining": limit_status.remaining,
            "retry_after": limit_status.retry_after
        }
    }

@app.post("/rate-limiters/")
async def create_rate_limiter(config: RateLimitConfig):
    """Create new rate limiter"""
    limiter_id = rate_limiter_manager.create_limiter(config)
    return {
        "limiter_id": limiter_id,
        "config": config.dict(),
        "message": "Rate limiter created successfully"
    }

@app.get("/rate-limiters/{limiter_id}/stats")
async def get_limiter_stats(limiter_id: str):
    """Get rate limiter statistics"""
    try:
        stats = rate_limiter_manager.get_stats(limiter_id)
        return stats.dict()
    except ValueError:
        raise HTTPException(status_code=404, detail="Rate limiter not found")

@app.get("/rate-limiters/")
async def list_rate_limiters():
    """List all rate limiters"""
    limiters = {}
    for limiter_id, limiter_data in rate_limiter_manager.limiters.items():
        limiters[limiter_id] = limiter_data["config"].dict()
    
    return {"limiters": limiters}

# Demo endpoints
@app.post("/demo/stress-test/{limiter_id}")
async def stress_test_limiter(limiter_id: str, requests: int = 100):
    """Stress test a rate limiter"""
    if limiter_id not in rate_limiter_manager.limiters:
        raise HTTPException(status_code=404, detail="Rate limiter not found")
    
    results = {"allowed": 0, "blocked": 0, "responses": []}
    
    # Simulate rapid requests
    for i in range(requests):
        try:
            status = rate_limiter_manager.check_rate_limit(limiter_id, f"test_client_{i % 10}")
            if status.allowed:
                results["allowed"] += 1
            else:
                results["blocked"] += 1
                results["responses"].append({
                    "request": i,
                    "blocked": True,
                    "retry_after": status.retry_after
                })
        except Exception as e:
            results["responses"].append({
                "request": i,
                "error": str(e)
            })
    
    # Get final stats
    stats = rate_limiter_manager.get_stats(limiter_id)
    
    return {
        "test_results": results,
        "final_stats": stats.dict(),
        "success_rate": results["allowed"] / requests * 100
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Rate Limiting & API Throttling",
        "algorithms": [algo.value for algo in RateLimitType],
        "scopes": [scope.value for scope in LimitScope],
        "endpoints": {
            "test": "/api/test",
            "strict": "/api/strict",
            "create_limiter": "/rate-limiters/",
            "limiter_stats": "/rate-limiters/{limiter_id}/stats",
            "list_limiters": "/rate-limiters/"
        },
        "demo": {
            "stress_test": "/demo/stress-test/{limiter_id}"
        },
        "features": [
            "Multiple rate limiting algorithms",
            "Configurable scopes (IP, User, Global)",
            "Real-time statistics",
            "Stress testing",
            "Custom rate limiters"
        ],
        "headers": {
            "X-User-ID": "Optional user ID for user-based limiting",
            "Retry-After": "Seconds to wait before retry"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
