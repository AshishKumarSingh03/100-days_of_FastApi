# Day 018 - PostgreSQL Integration & Optimization Basics

🎯 **Objective**
Integrate FastAPI with PostgreSQL and learn database optimization techniques for production applications.

📚 **Concepts Covered**
- PostgreSQL vs SQLite differences
- Async PostgreSQL with asyncpg
- Connection pooling configuration
- Query optimization basics
- Indexing strategies
- EXPLAIN ANALYZE for query profiling

🧠 **Theory**

## Why PostgreSQL?

**SQLite (Development):**
- File-based, no server needed
- Great for development and testing
- Limited concurrency
- No network access

**PostgreSQL (Production):**
- Client-server architecture
- ACID compliance
- Advanced features (JSONB, full-text search, geospatial)
- High concurrency support
- Replication and clustering

## Async PostgreSQL Setup

```python
from sqlalchemy.ext.asyncio import create_async_engine

DATABASE_URL = "postgresql+asyncpg://user:pass@localhost/dbname"

engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

## Connection Pooling

```python
engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,          # Connections kept open
    max_overflow=40,       # Extra connections allowed
    pool_timeout=30,       # Seconds to wait for connection
    pool_recycle=1800      # Recycle connections after 30 min
)
```

## Query Optimization

**Add Indexes:**
```python
# Single column index
op.create_index('ix_users_email', 'users', ['email'])

# Composite index
op.create_index('ix_posts_user_date', 'posts', ['user_id', 'created_at'])
```

**Use EXPLAIN:**
```python
result = await db.execute(
    "EXPLAIN ANALYZE SELECT * FROM users WHERE email = 'test@example.com'"
)
print(result.fetchall())
```

🔍 **Real-World Context**

PostgreSQL features used in production:
- **JSONB columns**: Store semi-structured data
- **Full-text search**: Better than LIKE queries
- **Array types**: Store lists efficiently
- **Window functions**: Complex analytics
- **CTEs**: Common Table Expressions for readability
