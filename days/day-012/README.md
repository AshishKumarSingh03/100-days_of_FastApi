# Day 012 - CRUD Operations with Database

🎯 **Objective**
Implement complete Create, Read, Update, Delete operations with SQLAlchemy async session.

📚 **Concepts Covered**
- Async CRUD patterns
- Transaction management
- Bulk operations
- Query optimization
- Error handling in database operations
- Repository pattern basics

🧠 **Theory**

## Async CRUD Patterns

**Create:**
```python
async def create_user(db: AsyncSession, user: UserCreate):
    db_user = User(**user.model_dump())
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user
```

**Read:**
```python
async def get_user(db: AsyncSession, user_id: int):
    return await db.get(User, user_id)
```

**Update:**
```python
async def update_user(db: AsyncSession, user_id: int, data: UserUpdate):
    user = await db.get(User, user_id)
    for field, value in data.model_dump().items():
        if value is not None:
            setattr(user, field, value)
    await db.commit()
    await db.refresh(user)
```

**Delete:**
```python
async def delete_user(db: AsyncSession, user_id: int):
    user = await db.get(User, user_id)
    await db.delete(user)
    await db.commit()
```

## Transaction Management

```python
try:
    async with db.begin():
        # Multiple operations
        user = await create_user(...)
        post = await create_post(...)
except Exception as e:
    # Automatic rollback on error
    raise HTTPException(500, str(e))
```

Atomicity ensures all-or-nothing execution.

## Bulk Operations

```python
# Bulk insert
db.add_all([user1, user2, user3])
await db.commit()

# Bulk update
await db.execute(update(User).values(active=True))
```

More efficient than individual operations.

🔍 **Real-World Context**

CRUD patterns in production:
- **Soft deletes**: Mark deleted instead of removing
- **Audit logging**: Track who changed what and when
- **Optimistic locking**: Prevent concurrent update conflicts
- **Batch processing**: Process thousands of records efficiently
