# Day 051 - Tasks

## Task 1: Basic Circuit Breaker

Implement circuit breaker:
1. Three states: CLOSED, OPEN, HALF_OPEN
2. Track failure count
3. Open circuit after N failures
4. Auto-close after timeout

---

## Task 2: State Transitions

Test state changes:
1. Start CLOSED (normal)
2. Fail 3 times → OPEN
3. Wait timeout → HALF_OPEN
4. Success → CLOSED
5. Verify each transition

---

## Task 3: Fallback Function

Add fallback mechanism:
1. When circuit OPEN, call fallback
2. Return cached data
3. Or default response
4. Test graceful degradation

---

## Task 4: Integrate with HTTP Client

Use with httpx requests:
```python
@CircuitBreaker(failure_threshold=3)
async def fetch_api(url):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()
```

---

## Task 5: Monitoring & Metrics

Track circuit state:
1. Log state transitions
2. Count successes/failures
3. Expose metrics endpoint
4. Alert on frequent opens

---

## 🧪 Assignment

Build **Resilient Service Gateway**:

**Requirements:**
- Circuit breaker for each external service
- Configurable thresholds per service:
  - Payment service: 2 failures → open
  - Email service: 5 failures → open
  - Analytics: 10 failures → open
- Fallback for each service:
  - Payment: Queue for later retry
  - Email: Log to file
  - Analytics: Skip silently
- Dashboard showing circuit states
- Manual override (force open/close/reset)

**Example scenario:**
```python
payment_breaker = CircuitBreaker(failure_threshold=2)
email_breaker = CircuitBreaker(failure_threshold=5)

@app.post("/checkout")
async def checkout(order_id: str):
    # Process payment
    payment = await payment_breaker.call(
        charge_payment, order_id,
        fallback=lambda: queue_payment(order_id)
    )
    
    # Send confirmation email
    await email_breaker.call(
        send_email, order_id,
        fallback=lambda: log_email(order_id)
    )
```

---

## 🚀 Advanced Challenge

1. **Sliding Window**: Count failures in last N minutes only
2. **Volume Threshold**: Only open if minimum requests made
3. **Automatic Retry**: In HALF_OPEN, try one request then decide
4. **Cascading Breakers**: Dependent circuits open together

**Next Day:** Redis Setup & Integration
