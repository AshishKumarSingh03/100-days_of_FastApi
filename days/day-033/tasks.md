# Day 033 - Tasks

## Task 1: Add CORS Middleware

Configure CORS:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

---

## Task 2: Add GZip Middleware

Enable compression:

```python
app.add_middleware(GZipMiddleware, minimum_size=500)
```

Test with large JSON responses.

---

## Task 3: Create Timing Middleware

Measure request duration:

```python
class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.time()
        response = await call_next(request)
        duration = time.time() - start
        response.headers["X-Response-Time"] = f"{duration:.3f}s"
        return response

app.add_middleware(TimingMiddleware)
```

---

## Task 4: Logging Middleware

Log all requests:

```python
class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        logger.info(f"{request.method} {request.url}")
        logger.info(f"Headers: {dict(request.headers)}")
        
        response = await call_next(request)
        
        logger.info(f"Status: {response.status_code}")
        return response
```

---

## Task 5: Middleware Order

Add multiple middleware in correct order:
1. Exception handler (first)
2. Logging
3. Timing
4. CORS
5. GZip (last)

Test that all work together.

---

## 🧪 Assignment

Build **Request Processing Pipeline**:

**Requirements:**
- Custom middleware stack (5+ middleware)
- Request ID generation and propagation
- Comprehensive logging
- Response timing
- Error tracking
- Request body logging (for debugging)

**Test:**
- Verify order of execution
- Check headers added correctly
- Measure performance impact
- Test error scenarios

---

## 🚀 Advanced Challenge

1. **Conditional Middleware**: Only run for certain paths
2. **Async Middleware**: Non-blocking operations
3. **Middleware Factory**: Parameterized middleware
4. **Performance Profiling**: Identify bottlenecks

**Next Day:** Logging Middleware Implementation
