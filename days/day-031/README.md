# Day 031 - Advanced Dependency Injection Patterns

🎯 **Objective**
Master advanced dependency injection patterns for building modular, testable, and maintainable FastAPI applications.

📚 **Concepts Covered**
- Dependency classes vs functions
- Nested dependencies (sub-dependencies)
- Generator dependencies with yield
- Dependency overriding for testing
- Class-based dependencies
- Complex DI graphs

🧠 **Theory**

## Dependency Classes

```python
class Pagination:
    def __init__(self, skip: int = 0, limit: int = 10):
        self.skip = skip
        self.limit = limit
    
    def validate(self):
        if self.limit > 100:
            raise HTTPException(400, "Limit too high")
        return self

@app.get("/items/")
async def get_items(pagination: Pagination = Depends()):
    return items[pagination.skip : pagination.skip + pagination.limit]
```

## Generator Dependencies

```python
async def get_db_session():
    db = AsyncSession()
    try:
        yield db
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    finally:
        await db.close()

@app.get("/users/")
async def get_users(db: AsyncSession = Depends(get_db_session)):
    return await db.execute(select(User))
```

## Dependency Override for Testing

```python
# In production
def get_current_user(token: str = Depends(oauth)):
    return decode_token(token)

# In tests
async def override_get_current_user():
    return User(id=1, email="test@example.com", role="admin")

app.dependency_overrides[get_current_user] = override_get_current_user
```

## Complex Dependency Graph

```python
def get_database():
    db = Database()
    yield db
    db.close()

def get_repository(db: Database = Depends(get_database)):
    return UserRepository(db)

def get_service(repo: UserRepository = Depends(get_repository)):
    return UserService(repo)

@app.post("/users")
async def create_user(
    service: UserService = Depends(get_service),
    data: UserCreate = Body(...)
):
    return await service.create(data)
```

FastAPI automatically resolves the entire graph!

🔍 **Real-World Context**

DI patterns in production:
- **Database sessions**: One per request
- **Authentication**: Get current user
- **Configuration**: Load settings once
- **External APIs**: Create/reuse clients
- **Logging**: Inject contextual loggers
- **Caching**: Redis/Memcached connections
