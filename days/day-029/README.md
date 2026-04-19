# Day 029 - Rate Limiting Implementation

🎯 **Objective**
Implement comprehensive rate limiting to protect your API from abuse and ensure fair usage.

📚 **Concepts Covered**
- Rate limiting algorithms (Fixed Window, Sliding Window, Token Bucket)
- SlowAPI integration
- Per-user vs per-IP rate limiting
- Tiered rate limits
- Rate limit headers
- Handling rate limit exceeded

🧠 **Theory**

## Rate Limiting Algorithms

**Fixed Window:**
```
100 requests per minute
[00:00-00:59] → 100 requests max
[01:00-01:59] → Reset to 100
```

**Sliding Window:**
```
Always looks back 60 seconds
More precise, prevents boundary exploitation
```

**Token Bucket:**
```
Bucket holds 100 tokens
Each request consumes 1 token
Tokens refill at constant rate
Allows bursting but sustainable rate limited
```

## Implementation with SlowAPI

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc):
    return JSONResponse(
        status_code=429,
        content={
            "error": "Rate limit exceeded",
            "detail": str(exc),
            "retry_after": exc.headers.get("Retry-After")
        }
    )

@app.get("/api/resource")
@limiter.limit("100/minute")
async def get_resource(request: Request):
    return {"data": "value"}
```

## Per-User Rate Limiting

```python
def get_user_identifier(request: Request) -> str:
    # Get user from JWT token if authenticated
    token = request.headers.get("Authorization")
    if token:
        try:
            payload = decode_token(token)
            return f"user:{payload['user_id']}"
        except:
            pass
    
    # Fallback to IP
    return f"ip:{get_remote_address(request)}"

limiter = Limiter(key_func=get_user_identifier)
```

🔍 **Real-World Context**

Rate limiting in production:
- **API Tiers**: Free (100/hr), Pro (1000/hr), Enterprise (unlimited)
- **Endpoint-Specific**: Login (5/min), Search (100/min), Export (10/day)
- **Geographic**: Different limits per region
- **Time-based**: Higher limits during off-peak
- **Burst Allowance**: Short bursts above limit allowed
