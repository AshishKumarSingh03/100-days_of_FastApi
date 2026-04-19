# Day 056 - Tasks

## Task 1: Basic Repository

Create generic repository:
1. CRUD operations (get, create, update, delete)
2. Type hints with generics
3. SQLAlchemy integration
4. Test with simple model

---

## Task 2: Custom Queries

Extend repository:
1. Add custom query methods
2. Filter by specific fields
3. Complex WHERE clauses
4. Order by, limit, offset

---

## Task 3: Service Layer Integration

Use repository in service:
1. Inject repository into service
2. Business logic in service layer
3. Repository handles data access
4. Clean separation of concerns

---

## Task 4: Multiple Repositories

Create repositories for different models:
1. UserRepository
2. ProductRepository
3. OrderRepository
4. Share common base logic

---

## Task 5: Unit Testing Repositories

Test repositories in isolation:
1. Mock database session
2. Test each method
3. Verify SQL queries generated
4. Test edge cases (not found, duplicates)

---

## 🧪 Assignment

Build **Complete Repository Layer**:

**Requirements:**
- Generic base repository with CRUD
- Specialized repositories for:
  - User (with auth methods)
  - Product (with search, filtering)
  - Order (with status queries, aggregations)
- Unit of Work pattern for transactions
- Dependency injection setup
- Comprehensive test suite

**Example structure:**
```python
# repositories/base.py
class BaseRepository:
    # Generic CRUD operations
    pass

# repositories/user.py
class UserRepository(BaseRepository):
    async def get_by_email(self, email: str):
        # Custom query
        pass
    
    async def get_active_users(self):
        # Filtered query
        pass

# services/user.py
class UserService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo
    
    async def register(self, data: UserCreate):
        # Business logic using repo
        pass
```

**Dependency Injection:**
```python
# dependencies.py
async def get_db_session() -> AsyncSession:
    async with engine.begin() as session:
        yield session

def get_user_repository(session: AsyncSession) -> UserRepository:
    return UserRepository(User, session)

async def get_user_service(
    user_repo: Depends(get_user_repository)
) -> UserService:
    return UserService(user_repo)
```

---

## 🚀 Advanced Challenge

1. **Specification Pattern**: Composable query builders
2. **CQRS**: Separate read/write repositories
3. **Event Sourcing**: Store events instead of state
4. **Multi-Database**: Abstract across different DBs

**Next Day:** Advanced Repository Patterns
