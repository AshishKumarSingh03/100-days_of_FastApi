# Day 068 - Testing Strategies

🎯 **Objective**
Master comprehensive testing strategies for FastAPI applications.

📚 **Concepts Covered**
- Unit testing
- Integration testing
- End-to-end testing
- Mocking and fixtures
- Test databases
- Performance testing
- Contract testing

## Implementation

**Unit Testing:**
```python
import pytest
from unittest.mock import Mock, AsyncMock

async def test_user_service_create_user():
    # Mock repository
    mock_repo = AsyncMock()
    mock_repo.get_by_email.return_value = None
    mock_repo.create.return_value = User(id=1, email="test@example.com")
    
    # Create service with mock
    service = UserService(user_repo=mock_repo)
    
    # Test
    result = await service.register_user(
        UserCreate(email="test@example.com", password="password")
    )
    
    # Assertions
    assert result.email == "test@example.com"
    mock_repo.get_by_email.assert_called_once()
    mock_repo.create.assert_called_once()
```

**Integration Testing:**
```python
@pytest.mark.asyncio
async def test_create_user_integration(client, test_db):
    # Setup test data
    user_data = {
        "email": "test@example.com",
        "password": "password123",
        "name": "Test User"
    }
    
    # Make request
    response = await client.post("/api/users", json=user_data)
    
    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == user_data["email"]
    assert "id" in data
    
    # Verify in database
    db_user = await test_db.get(User, data["id"])
    assert db_user is not None
```

**Test Fixtures:**
```python
# conftest.py
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

@pytest.fixture
async def test_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with AsyncSession(engine) as session:
        yield session
    
    await engine.dispose()

@pytest.fixture
async def client(test_db):
    app.dependency_overrides[get_db] = lambda: test_db
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()

@pytest.fixture
def sample_user():
    return User(
        id=1,
        email="test@example.com",
        password_hash="hashed_password"
    )
```

🔍 **Real-World Context**
Production reliability, regression prevention, CI/CD pipelines, quality assurance, TDD
