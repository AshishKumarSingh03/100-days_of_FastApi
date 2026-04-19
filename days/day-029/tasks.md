# Day 029 - Tasks

## Task 1: Install SlowAPI

Setup rate limiting:

```bash
pip install slowapi
```

Configure in your app.

---

## Task 2: Basic Rate Limiting

Add simple limits:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/public")
@limiter.limit("100/minute")
async def public_endpoint(request: Request):
    return {"message": "Hello"}
```

---

## Task 3: Per-Endpoint Limits

Apply different limits:

```python
# Login - strict
@app.post("/auth/login")
@limiter.limit("5/minute")
async def login(request: Request):
    pass

# Search - moderate
@app.get("/search")
@limiter.limit("30/minute")
async def search(request: Request):
    pass

# Public API - generous
@app.get("/api/data")
@limiter.limit("1000/hour")
async def get_data(request: Request):
    pass
```

---

## Task 4: Custom Rate Limit Key

Implement user-based limiting:

```python
def get_client_key(request: Request) -> str:
    auth = request.headers.get("Authorization")
    if auth and auth.startswith("Bearer "):
        token = auth[7:]
        payload = decode_token(token)
        return f"user:{payload.get('user_id')}"
    
    return f"ip:{request.client.host}"

limiter = Limiter(key_func=get_client_key)
```

---

## Task 5: Test Rate Limiting

Verify limits work:

1. Use tool like `ab` or `wrk` for load testing
2. Exceed limit → Get 429 error
3. Wait for reset → Can access again
4. Check headers: X-RateLimit-Limit, X-RateLimit-Remaining, Retry-After

---

## 🧪 Assignment

Build **Tiered Rate Limiting System**:

**Tiers:**
- Guest: 10 requests/minute
- Authenticated User: 100 requests/minute
- Premium User: 1000 requests/minute
- Admin: No limit

**Requirements:**
- Detect user tier from JWT
- Apply appropriate limit
- Return rate limit headers
- Graceful error messages
- Configurable limits via env vars

**Test Scenarios:**
- Guest hits limit quickly
- User can make more requests
- Premium has high limits
- Same IP, different users → Separate limits

---

## 🚀 Advanced Challenge

1. **Dynamic Limits**: Adjust based on server load
2. **Queue System**: Queue requests instead of rejecting
3. **Paid Overage**: Allow purchasing extra quota
4. **Analytics Dashboard**: Show users their usage

**Next Day:** Mini Project - Full Auth System
