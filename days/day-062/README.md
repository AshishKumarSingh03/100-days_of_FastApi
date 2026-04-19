# Day 062 - API Versioning Strategies

🎯 **Objective**
Learn different approaches to versioning APIs for backward compatibility and evolution.

📚 **Concepts Covered**
- URL path versioning
- Query parameter versioning
- Header versioning
- Media type versioning
- Deprecation strategies
- Migration paths

## Implementation

**URL Path Versioning:**
```python
# Version 1
@app.get("/api/v1/users/{user_id}")
async def get_user_v1(user_id: int):
    return {"id": user_id, "name": "John"}

# Version 2 - Breaking changes
@app.get("/api/v2/users/{user_id}")
async def get_user_v2(user_id: int):
    return {
        "data": {
            "id": user_id,
            "attributes": {
                "full_name": "John Doe",
                "email": "john@example.com"
            }
        }
    }
```

**Query Parameter Versioning:**
```python
@app.get("/api/users/{user_id}")
async def get_user(
    user_id: int,
    version: str = "v1"
):
    if version == "v2":
        return {"data": {"id": user_id, "full_name": "John Doe"}}
    else:
        return {"id": user_id, "name": "John"}
```

**Header Versioning:**
```python
@app.get("/api/users/{user_id}")
async def get_user(
    user_id: int,
    request: Request
):
    version = request.headers.get("API-Version", "v1")
    
    if version == "v2":
        return {"data": {"id": user_id}}
    else:
        return {"id": user_id}
```

**Deprecation Middleware:**
```python
@app.middleware("http")
async def deprecation_notice(request: Request, call_next):
    response = await call_next(request)
    
    # Add deprecation headers
    if "/api/v1/" in request.url.path:
        response.headers["Deprecation"] = "true"
        response.headers["Sunset"] = "2024-12-31"
        response.headers["Link"] = '</api/v2/users>; rel="successor-version"'
    
    return response
```

🔍 **Real-World Context**
Public APIs, SaaS products, mobile app backends, microservices contracts, third-party integrations
