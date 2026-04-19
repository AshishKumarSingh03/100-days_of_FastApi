# Day 034 - Tasks

## Task 1: Basic Logging Middleware

Implement request/response logger with correlation IDs.

---

## Task 2: Structured Logging

Use JSON format:
```python
import json
log_data = {
    "correlation_id": correlation_id,
    "method": request.method,
    "path": request.url.path,
    "status": response.status_code,
    "duration_ms": duration * 1000
}
logger.info(json.dumps(log_data))
```

---

## Task 3: Request Body Logging

Log request bodies for POST/PUT (careful with sensitive data!).

---

## Task 4: Performance Metrics

Track slow requests (>1s), log endpoint statistics.

---

## Task 5: Error Tracking

Integrate with Sentry or similar for error monitoring.

---

## 🧪 Assignment

Build production logging system with structured logs, correlation IDs, and performance tracking.

**Next Day:** Custom Middleware for Request/Response Processing
