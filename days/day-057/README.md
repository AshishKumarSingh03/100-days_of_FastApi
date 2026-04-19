# Day 057 - Advanced Repository Patterns

🎯 **Objective**
Master advanced repository patterns including specifications, unit of work, and CQRS.

📚 **Concepts Covered**
- Specification pattern for complex queries
- Unit of Work for transaction management
- CQRS (Command Query Responsibility Segregation)
- Read/Write model separation
- Optimistic locking
- Soft deletes

## Implementation

**Specification Pattern:**
```python
from typing import Protocol, TypeVar, Generic
from sqlalchemy import select, and_

T = TypeVar('T')

class Specification(Protocol[T]):
    def to_sqlalchemy(self) -> any:
        ...

class UserByAgeSpec(Specification):
    def __init__(self, min_age: int, max_age: int):
        self.min_age = min_age
        self.max_age = max_age
    
    def to_sqlalchemy(self):
        return and_(
            User.age >= self.min_age,
            User.age <= self.max_age
        )

class UserRepository(BaseRepository):
    async def find_by_spec(self, spec: Specification) -> List[T]:
        query = select(self.model).where(spec.to_sqlalchemy())
        result = await self.session.execute(query)
        return result.scalars().all()

# Usage
spec = UserByAgeSpec(min_age=18, max_age=30)
users = await user_repo.find_by_spec(spec)
```

**Unit of Work:**
```python
class UnitOfWork:
    def __init__(self, session: AsyncSession):
        self.session = session
        self._user_repo = None
        self._product_repo = None
    
    @property
    def users(self) -> UserRepository:
        if self._user_repo is None:
            self._user_repo = UserRepository(User, self.session)
        return self._user_repo
    
    @property
    def products(self) -> ProductRepository:
        if self._product_repo is None:
            self._product_repo = ProductRepository(Product, self.session)
        return self._product_repo
    
    async def commit(self):
        await self.session.commit()
    
    async def rollback(self):
        await self.session.rollback()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            await self.rollback()
        else:
            await self.commit()

# Usage in service
async def create_order(uow: UnitOfWork, data: OrderCreate):
    async with uow:
        # Check user exists
        user = await uow.users.get_by_id(data.user_id)
        if not user:
            raise HTTPException(404, "User not found")
        
        # Create order
        order = await uow.orders.create(data.dict())
        
        # Update user's order count
        await uow.users.update(user.id, {"order_count": user.order_count + 1})
        
        # Both operations commit together
        return order
```

🔍 **Real-World Context**
Complex enterprise systems, audit trails, eventual consistency, domain-driven design implementations
