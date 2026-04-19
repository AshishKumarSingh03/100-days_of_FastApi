# Day 056 - Repository Pattern Fundamentals

🎯 **Objective**
Learn the repository pattern to abstract data access and create maintainable, testable code.

📚 **Concepts Covered**
- Repository pattern benefits
- Interface segregation
- Unit of Work pattern
- Generic repositories
- Query abstraction
- Testing advantages

## Implementation

**Basic Repository:**
```python
from typing import Generic, TypeVar, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

T = TypeVar('T')

class BaseRepository(Generic[T]):
    def __init__(self, model: type, session: AsyncSession):
        self.model = model
        self.session = session
    
    async def get_by_id(self, id: int) -> Optional[T]:
        result = await self.session.get(self.model, id)
        return result
    
    async def get_all(self, limit: int = 100) -> List[T]:
        result = await self.session.execute(
            select(self.model).limit(limit)
        )
        return result.scalars().all()
    
    async def create(self, data: dict) -> T:
        obj = self.model(**data)
        self.session.add(obj)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj
    
    async def update(self, id: int, data: dict) -> Optional[T]:
        obj = await self.get_by_id(id)
        if obj:
            for key, value in data.items():
                setattr(obj, key, value)
            await self.session.commit()
            await self.session.refresh(obj)
            return obj
        return None
    
    async def delete(self, id: int) -> bool:
        obj = await self.get_by_id(id)
        if obj:
            await self.session.delete(obj)
            await self.session.commit()
            return True
        return False

# Specific Repository
class UserRepository(BaseRepository):
    async def get_by_email(self, email: str) -> Optional[T]:
        result = await self.session.execute(
            select(self.model).where(self.model.email == email)
        )
        return result.scalar_one_or_none()
    
    async def get_active_users(self) -> List[T]:
        result = await self.session.execute(
            select(self.model).where(self.model.is_active == True)
        )
        return result.scalars().all()
```

**Usage in Service Layer:**
```python
class UserService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo
    
    async def get_user(self, user_id: int) -> dict:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(404, "User not found")
        return user
    
    async def register_user(self, data: UserCreate) -> dict:
        # Check if email exists
        existing = await self.user_repo.get_by_email(data.email)
        if existing:
            raise HTTPException(400, "Email already registered")
        
        # Create user
        return await self.user_repo.create(data.dict())
```

🔍 **Real-World Context**
Enterprise applications, microservices with multiple data sources, testable architectures, domain-driven design
