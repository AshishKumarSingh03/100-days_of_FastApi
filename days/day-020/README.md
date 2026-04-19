# Day 020 - Mini Project: User & Orders API with Database

🎯 **Objective**
Build a complete e-commerce backend with Users and Orders, applying all database concepts from Phase 2.

📚 **Concepts Covered**
- PostgreSQL database with SQLAlchemy
- Alembic migrations for schema management
- Complete CRUD operations
- Relationships (User → Orders → OrderItems)
- Async database operations
- Proper error handling and validation

🧠 **Theory**

## Database Schema

```
users
├── id (PK)
├── email (unique)
├── name
├── password_hash
└── created_at

orders
├── id (PK)
├── user_id (FK → users)
├── status (pending/completed/cancelled)
├── total_amount
└── created_at

order_items
├── id (PK)
├── order_id (FK → orders)
├── product_name
├── quantity
└── price
```

## Project Structure

```
day-020-project/
├── main.py
├── config/
│   └── settings.py
├── database/
│   ├── connection.py
│   └── base.py
├── models/
│   ├── user.py
│   ├── order.py
│   └── order_item.py
├── schemas/
│   ├── user.py
│   ├── order.py
│   └── order_item.py
├── routers/
│   ├── users.py
│   ├── orders.py
│   └── health.py
├── services/
│   ├── user_service.py
│   ├── order_service.py
│   └── validators.py
└── alembic/
    └── versions/
```

## Key Implementation Points

**Async Session Management:**
```python
async def get_db() -> AsyncSession:
    async with async_session() as session:
        yield session
```

**Relationship Queries:**
```python
# Get user with all orders
user = await db.get(User, user_id)
await db.refresh(user, attribute_names=['orders'])
```

**Transaction Management:**
```python
async with db.begin():
    order = Order(**order_data)
    db.add(order)
    # Items automatically saved with cascade
```

🔍 **Real-World Context**

This project demonstrates:
- E-commerce order management
- Customer relationship management
- Inventory tracking basics
- Transaction safety
- Data integrity through foreign keys
