# Day 031 - Tasks

## Task 1: Create Dependency Class

Build reusable dependency:

```python
class CommonQueryParams:
    def __init__(
        self,
        skip: int = 0,
        limit: int = 100,
        sort_by: str | None = None,
        order: str = "asc"
    ):
        self.skip = skip
        self.limit = min(limit, 100)
        self.sort_by = sort_by
        self.order = order

@app.get("/items")
async def get_items(params: CommonQueryParams = Depends()):
    # Use params.skip, params.limit, etc.
    pass
```

---

## Task 2: Generator Dependency

Implement cleanup pattern:

```python
@asynccontextmanager
async def get_redis():
    redis = await aioredis.from_url(settings.REDIS_URL)
    try:
        yield redis
    finally:
        await redis.close()

@app.get("/cache/{key}")
async def get_cache(key: str, redis=Depends(get_redis)):
    return await redis.get(key)
```

---

## Task 3: Sub-dependencies

Create dependency chain:

```python
def get_db():
    db = create_connection()
    yield db
    db.close()

def get_user_repo(db=Depends(get_db)):
    return UserRepository(db)

def get_user_service(repo=Depends(get_user_repo)):
    return UserService(repo)

@app.get("/users/me")
async def get_me(service=Depends(get_user_service)):
    return await service.get_current()
```

---

## Task 4: Override Dependencies for Testing

Set up test overrides:

```python
# test_main.py
def test_endpoint():
    app.dependency_overrides[get_current_user] = lambda: mock_user
    app.dependency_overrides[get_db] = override_get_db
    
    response = client.get("/protected")
    
    app.dependency_overrides.clear()
```

---

## Task 5: Complex DI Graph

Build multi-layer dependencies:

1. Database connection
2. Repository layer
3. Service layer  
4. Router layer

Each depends on the previous. Test the entire graph works together.

---

## 🧪 Assignment

Build **Complete DI System**:

**Requirements:**
- 5+ custom dependency classes
- Generator dependencies with cleanup
- Sub-dependencies (3+ levels deep)
- Override system for testing
- Proper error handling in generators

**Example Structure:**
```
Config → Database → Repository → Service → Router
   ↓         ↓           ↓          ↓
 Logger   Session     Query      Business
```

---

## 🚀 Advanced Challenge

1. **Conditional Dependencies**: Different implementations based on env
2. **Lazy Dependencies**: Only initialize when accessed
3. **Cached Dependencies**: Reuse expensive initializations
4. **Async Context Managers**: Complex lifecycle management

**Next Day:** Lifespan Events & Application Startup Logic
