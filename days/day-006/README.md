# Day 006 - Dependency Injection Basics (Depends)

🎯 **Objective**
Master FastAPI's powerful dependency injection system to write reusable, testable, and maintainable code.

📚 **Concepts Covered**
- `Depends()` and sub-dependencies
- Generator dependencies with `yield`
- Class-based dependencies
- Dependency overriding for testing
- Common DI patterns (DB sessions, auth, pagination)
- Dependency caching

🧠 **Theory**

## Why Dependency Injection?

**The Problem:**
- Repeated code in multiple endpoints (auth checks, DB sessions)
- Hard to test (dependencies hardcoded)
- Tight coupling between components
- Configuration scattered throughout codebase

**DI Solution:**
- Extract common logic into reusable functions
- Declare dependencies in route signatures
- FastAPI handles instantiation and cleanup
- Easy to override for testing

## How Depends() Works

```python
async def get_db():
    db = create_connection()
    try:
        yield db
    finally:
        db.close()

@app.get("/users/")
async def get_users(db: Session = Depends(get_db)):
    return db.query(User).all()
```

FastAPI:
1. Calls `get_db()`
2. Gets yielded value (`db`)
3. Injects into endpoint parameter
4. Executes `finally` block after response

## Sub-dependencies

Dependencies can have their own dependencies:

```python
async def get_user(db: Session = Depends(get_db)):
    # Uses get_db internally
    pass

async def get_current_user(
    token: str,
    user: dict = Depends(get_user)
):
    # Uses get_user
    pass
```

Creates a dependency chain that FastAPI resolves automatically.

🔍 **Real-World Context**

DI is used everywhere in production:
- **Database Sessions**: One session per request
- **Authentication**: Get current user from token
- **Configuration**: Load settings once, inject everywhere
- **External APIs**: Create/reuse HTTP clients
- **Logging**: Inject contextual loggers
- **Rate Limiting**: Track requests per user

Testing benefits:
- Override `get_db` with mock database
- Override `get_current_user` with test user
- Test business logic without real dependencies
