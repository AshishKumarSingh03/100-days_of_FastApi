# Day 061 - Tasks

## Task 1: Basic Decorator

Create decorator pattern:
1. Component interface
2. Concrete component
3. Decorator base class
4. Concrete decorator

---

## Task 2: Multiple Decorators

Stack decorators:
1. Create 3 different decorators
2. Apply multiple to same object
3. Verify order matters
4. Test each independently

---

## Task 3: Caching Decorator

Implement cache decorator:
1. Decorate expensive function
2. Check cache first
3. Cache result on miss
4. TTL support

---

## Task 4: Adapter Pattern

Adapt incompatible interface:
1. Legacy class with old API
2. New interface expected
3. Adapter bridges gap
4. Client uses adapter

---

## Task 5: Logging Decorator

Add cross-cutting concern:
1. Decorate service methods
2. Log method calls
3. Log parameters and results
4. Measure execution time

---

## 🧪 Assignment

Build **Enhanced Repository with Decorators**:

**Requirements:**
- Base repository with CRUD
- Decorators to add functionality:
  - **CachingDecorator**: Cache get operations
  - **LoggingDecorator**: Log all operations
  - **ValidationDecorator**: Validate data before save
  - **RetryDecorator**: Retry failed operations
  - **MetricsDecorator**: Track operation counts/times
- Stackable decorators:
  ```python
  repo = UserRepository(User, session)
  repo = CachingDecorator(repo, redis)
  repo = LoggingDecorator(repo)
  repo = MetricsDecorator(repo, metrics_client)
  ```
- Adapter for legacy repositories:
  - Old sync repository
  - Adapt to new async interface
  - Maintain backward compatibility

**Example decorator:**
```python
class CachingRepository(BaseRepository):
    def __init__(self, repo: BaseRepository, cache: Redis):
        self._repo = repo
        self._cache = cache
    
    async def get_by_id(self, id: int):
        cached = await self._cache.get(f"entity:{id}")
        if cached:
            return json.loads(cached)
        
        entity = await self._repo.get_by_id(id)
        await self._cache.setex(
            f"entity:{id}",
            3600,
            json.dumps(entity)
        )
        return entity
```

---

## 🚀 Advanced Challenge

1. **Dynamic Proxy**: Runtime decorator generation
2. **Aspect-Oriented Programming**: Separate concerns cleanly
3. **Null Object Pattern**: Handle null cases gracefully
4. **Facade Pattern**: Simplify complex subsystems

**Next Day:** API Versioning Strategies
