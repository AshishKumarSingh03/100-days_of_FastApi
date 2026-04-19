# Day 006 - Tasks

## Task 1: Basic Dependency

Create a database session dependency:

1. Create `get_db()` generator function
2. Yields a mock database connection
3. Use in multiple endpoints
4. Verify cleanup happens after request

---

## Task 2: Authentication Dependency

Implement user authentication DI:

1. `get_current_user(token: str)` - Validate token
2. Return user dict or raise 401
3. Protect endpoints with `user: dict = Depends(get_current_user)`

**Test:** Call with and without valid token

---

## Task 3: Pagination Dependency

Create reusable pagination DI:

```python
async def get_pagination(
    skip: int = 0,
    limit: int = 10
) -> dict:
    return {"skip": skip, "limit": limit}
```

Use in multiple endpoints

---

## Task 4: Sub-dependencies

Build dependency chain:

1. `get_db()` → Database connection
2. `get_user_collection(db=Depends(get_db))` → Collection instance
3. Endpoint uses `collection=Depends(get_user_collection)`

---

## Task 5: Class-based Dependency

Create class-based dependency for settings:

```python
class Settings:
    def __init__(self):
        self.app_name = "My API"
        self.version = "1.0.0"

def get_settings() -> Settings:
    return Settings()
```

---

## 🧪 Assignment

Build a **Task Management System** with comprehensive DI:

**Dependencies:**
- `get_db()` - Database session
- `get_current_user()` - Auth check
- `get_pagination()` - Pagination params
- `get_query_params()` - Common query params (search, sort)

**Endpoints:**
- All use dependencies instead of inline logic
- Protected routes require authentication
- Consistent pagination across list endpoints

---

## 🚀 Advanced Challenge

1. **Dependency Override**: Set up test mode with mock dependencies
2. **Caching**: Use `functools.lru_cache` for expensive dependencies
3. **Context Manager**: Track dependency usage timing

---

## Submission Checklist

- [ ] All 5 tasks completed
- [ ] Assignment implemented
- [ ] Dependencies are reusable
- [ ] Tested with Swagger UI

**Next Day:** Project Structure & Modularization
