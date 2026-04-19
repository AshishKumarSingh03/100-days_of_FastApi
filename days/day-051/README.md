# Day 051 - Circuit Breaker Pattern

🎯 **Objective**
Implement the circuit breaker pattern to prevent cascading failures and build fault-tolerant systems.

📚 **Concepts Covered**
- Circuit states (CLOSED, OPEN, HALF_OPEN)
- Failure threshold
- Recovery timeout
- Half-open testing
- Fallback mechanisms
- State monitoring

## Implementation

**Basic Circuit Breaker:**
```python
from enum import Enum
from datetime import datetime, timedelta

class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, don't attempt
    HALF_OPEN = "half_open"  # Testing if recovered

class CircuitBreaker:
    def __init__(self, failure_threshold=5, recovery_timeout=60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.state = CircuitState.CLOSED
        self.last_failure_time = None
    
    async def call(self, func, *args, fallback=None, **kwargs):
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
            else:
                if fallback:
                    return await fallback()
                raise Exception("Circuit is OPEN")
        
        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            if fallback and self.state == CircuitState.OPEN:
                return await fallback()
            raise
    
    def _on_success(self):
        self.failures = 0
        self.state = CircuitState.CLOSED
    
    def _on_failure(self):
        self.failures += 1
        self.last_failure_time = datetime.now()
        if self.failures >= self.failure_threshold:
            self.state = CircuitState.OPEN
    
    def _should_attempt_reset(self):
        if not self.last_failure_time:
            return True
        elapsed = datetime.now() - self.last_failure_time
        return elapsed.total_seconds() > self.recovery_timeout

# Usage
breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=60)

async def fetch_with_breaker(url):
    async def fallback():
        return {"error": "Service unavailable", "cached": True}
    
    return await breaker.call(
        make_http_request,
        url,
        fallback=fallback
    )
```

🔍 **Real-World Context**
Microservices resilience, database connection failures, third-party API dependencies, payment gateway failures
