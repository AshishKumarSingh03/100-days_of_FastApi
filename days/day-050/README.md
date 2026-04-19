# Day 050 - Retry Logic & Resilient APIs

🎯 **Objective**
Implement robust retry mechanisms and build resilient API clients that handle failures gracefully.

📚 **Concepts Covered**
- Exponential backoff
- Jitter for retry randomization
- Max retry attempts
- Retry on specific exceptions
- Circuit breaker pattern intro
- Idempotency considerations

🧠 **Theory**

## Implementation

**Exponential Backoff:**
```python
import asyncio
from functools import wraps

def retry(max_attempts=3, base_delay=1.0, exponential_base=2):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        raise
                    
                    delay = base_delay * (exponential_base ** attempt)
                    print(f"Attempt {attempt + 1} failed. Retrying in {delay}s...")
                    await asyncio.sleep(delay)
            return None
        return wrapper
    return decorator

@retry(max_attempts=3)
async def fetch_data(url):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()
```

**With Jitter:**
```python
import random

async def retry_with_jitter(func, max_attempts=3):
    for attempt in range(max_attempts):
        try:
            return await func()
        except Exception as e:
            if attempt == max_attempts - 1:
                raise
            
            # Exponential backoff with jitter
            base_delay = 2 ** attempt
            jitter = random.uniform(0, base_delay * 0.1)
            delay = base_delay + jitter
            
            await asyncio.sleep(delay)
```

🔍 **Real-World Context**
Flaky network calls, rate-limited APIs, transient database errors, temporary service unavailability
