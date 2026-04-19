# Day 035 - Custom Middleware for Request/Response Processing

🎯 **Objective**
Build custom middleware for advanced request/response manipulation including body modification, header injection, and data transformation.

📚 **Concepts Covered**
- Request body modification
- Response body compression/transformation  
- Header manipulation
- Content-Type handling
- Conditional processing
- Middleware composition

## Common Patterns

**Request Validation:**
```python
class RequestValidationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        if request.method in ["POST", "PUT"]:
            content_type = request.headers.get("Content-Type", "")
            if "application/json" not in content_type:
                return JSONResponse(
                    status_code=415,
                    detail="Content-Type must be application/json"
                )
        return await call_next(request)
```

**Response Transformation:**
```python
class ResponseWrapperMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        
        # Wrap all responses in standard format
        if response.status_code == 200:
            body = await response.body()
            response = Response(
                content=json.dumps({"data": json.loads(body), "success": True}),
                status_code=response.status_code,
                headers=response.headers,
                media_type="application/json"
            )
        
        return response
```

🔍 **Real-World Context**
API gateways, BFF pattern, legacy system integration
