# Day 033 - Middleware Basics in FastAPI

🎯 **Objective**
Learn to use middleware for cross-cutting concerns like logging, authentication, and request/response processing.

📚 **Concepts Covered**
- What is middleware
- HTTP middleware pattern
- Built-in FastAPI middleware
- Custom middleware creation
- Middleware execution order
- Performance considerations

🧠 **Theory**

## What is Middleware?

Middleware functions run **before and after** every request:

```
Request → Middleware 1 → Middleware 2 → Endpoint → Response
           ↓              ↓                           ↓
        Before 1       Before 2                 After 2 → After 1
```

## Built-in Middleware

**CORS Middleware:**
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**GZip Middleware:**
```python
from fastapi.middleware.gzip import GZipMiddleware

app.add_middleware(GZipMiddleware, minimum_size=1000)
```

## Custom Middleware

```python
from starlette.middleware.base import BaseHTTPMiddleware

class CustomMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        # Before request
        start_time = time.time()
        request.state.custom_data = "value"
        
        # Process request
        response = await call_next(request)
        
        # After response
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        
        return response

app.add_middleware(CustomMiddleware)
```

🔍 **Real-World Context**

Middleware use cases:
- **Logging**: Request/response logging
- **Authentication**: Token validation
- **Rate Limiting**: Request counting
- **Compression**: GZip responses
- **Security**: Headers, CSRF protection
- **Tracing**: Request ID propagation
