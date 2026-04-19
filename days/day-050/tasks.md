# Day 050 - Tasks

## Task 1: Basic Retry Decorator

Create retry decorator:
1. Configurable max attempts
2. Fixed delay between retries
3. Log each retry attempt
4. Test with flaky function

---

## Task 2: Exponential Backoff

Implement exponential backoff:
1. Delay doubles each attempt
2. Start with 1 second
3. Max 5 attempts
4. Measure total wait time

---

## Task 3: Add Jitter

Randomize delays:
1. Add 10% randomness to delay
2. Prevents thundering herd
3. Test concurrent requests
4. Verify spread in retry times

---

## Task 4: Selective Retry

Retry only on specific errors:
1. Retry on 503, 429 status codes
2. Don't retry on 400, 404
3. Different delays per error type
4. Log error details

---

## Task 5: Integrate with httpx

Build resilient HTTP client:
```python
@retry(max_attempts=3, base_delay=1.0)
async def resilient_get(url):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return response
```

---

## 🧪 Assignment

Build **Resilient API Client**:

**Requirements:**
- Automatic retry on transient failures
- Exponential backoff with jitter
- Different strategies per error type:
  - 429 (Rate limit): Wait for Retry-After header
  - 503 (Unavailable): Exponential backoff
  - Network error: Immediate retry
- Max 5 attempts total
- Comprehensive logging
- Metrics (success rate, avg attempts)

**Test scenarios:**
- Simulate flaky API (fails 50%)
- Rate limiting responses
- Network timeouts
- Verify eventual success

---

## 🚀 Advanced Challenge

1. **Circuit Breaker**: Stop retrying if failure rate too high
2. **Fallback Response**: Return cached/default on repeated failures
3. **Adaptive Retry**: Adjust strategy based on recent success rate
4. **Bulkhead Pattern**: Isolate failing endpoints

**Next Day:** Circuit Breaker Pattern
