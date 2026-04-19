# Day 044 - Sorting & Query Optimization

🎯 **Objective**
Master query optimization techniques including sorting, indexing, and efficient database queries.

📚 **Concepts Covered**
- Dynamic sorting
- Multi-column sorting
- Index usage for sorting
- Query optimization (avoid N+1)
- Eager loading strategies
- Database-specific optimizations

## Implementation

```python
from fastapi import FastAPI, Query
from typing import Optional

app = FastAPI()

@app.get("/products")
async def get_products(
    sort_by: str = Query("created_at"),
    order: str = Query("desc", regex="^(asc|desc)$"),
    skip: int = 0,
    limit: int = 20
):
    # Validate sort field to prevent SQL injection
    allowed_sort_fields = ["name", "price", "created_at", "popularity"]
    if sort_by not in allowed_sort_fields:
        sort_by = "created_at"
    
    # Build query with dynamic sorting
    sort_column = getattr(Product, sort_by)
    if order == "desc":
        sort_column = sort_column.desc()
    
    query = select(Product).order_by(sort_column).offset(skip).limit(limit)
    
    # Use eager loading to avoid N+1
    query = query.options(
        joinedload(Product.category),
        joinedload(Product.reviews)
    )
    
    results = await db.execute(query)
    return results.scalars().all()
```

## Optimization Techniques

1. **Add Indexes:**
   ```python
   __table_args__ = (
       Index('ix_products_category', 'category_id'),
       Index('ix_products_price', 'price'),
       Index('ix_products_created_at', 'created_at'),
   )
   ```

2. **Use EXPLAIN ANALYZE:**
   ```python
   result = await db.execute(
       text("EXPLAIN ANALYZE " + str(query))
   )
   print(result.fetchall())
   ```

3. **Avoid SELECT *:**
   ```python
   # Only select needed columns
   query = select(Product.id, Product.name, Product.price)
   ```

🔍 **Real-World Context**
High-traffic APIs, large datasets, real-time analytics, search optimization
