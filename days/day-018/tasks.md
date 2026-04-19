# Day 018 - Tasks

## Task 1: Setup PostgreSQL

Install and configure PostgreSQL:

1. Install PostgreSQL locally or use Docker
2. Create database: `CREATE DATABASE fastapi_db;`
3. Create user with permissions
4. Update DATABASE_URL in .env

---

## Task 2: Migrate to PostgreSQL

Switch from SQLite:

1. Update database.py connection string
2. Install asyncpg: `pip install asyncpg`
3. Run migrations on PostgreSQL
4. Test CRUD operations

---

## Task 3: Configure Connection Pool

Optimize connection settings:

1. Set pool_size=10, max_overflow=20
2. Enable pool_pre_ping for health checks
3. Monitor connection usage
4. Test under load with multiple requests

---

## Task 4: Add Indexes

Improve query performance:

1. Identify slow queries (queries with WHERE, ORDER BY)
2. Add indexes on frequently queried columns
3. Add composite indexes for multi-column filters
4. Test query speed before/after

---

## Task 5: Query Analysis

Use EXPLAIN ANALYZE:

1. Run EXPLAIN on your queries
2. Understand query plans
3. Identify sequential scans vs index scans
4. Optimize based on analysis

---

## 🧪 Assignment

Build **Optimized Blog API** with PostgreSQL:

**Requirements:**
- PostgreSQL database with proper schema
- Connection pooling configured
- Indexes on all foreign keys
- Composite indexes for common queries
- Full-text search for post titles

**Example Full-Text Search:**
```sql
SELECT * FROM posts 
WHERE to_tsvector(title) @@ to_tsquery('search term');
```

---

## 🚀 Advanced Challenge

1. **Materialized Views**: Pre-compute complex queries
2. **Database Triggers**: Auto-update timestamps
3. **Partitioning**: Split large tables by date
4. **Replication**: Setup read replica for scaling reads

**Next Day:** MongoDB Integration with Motor
