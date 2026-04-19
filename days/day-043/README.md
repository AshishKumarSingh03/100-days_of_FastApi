# Day 043 - Filtering APIs

🎯 **Objective**
Build flexible and powerful filtering systems for querying data.

📚 **Concepts Covered**
- Query parameter filtering
- Complex filter combinations
- Search functionality
- Date range filters
- Nested filters (JSON)
- Performance with filters

## Implementation

```python
from fastapi import FastAPI, Query
from typing import Optional, List

app = FastAPI()

@app.get("/products")
async def get_products(
    # Simple filters
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    
    # Multiple values
    tags: Optional[List[str]] = Query(None),
    
    # Search
    search: Optional[str] = None,
    
    # Date range
    created_after: Optional[datetime] = None,
    created_before: Optional[datetime] = None,
    
    # Pagination
    skip: int = 0,
    limit: int = 20
):
    query = select(Product)
    
    if category:
        query = query.where(Product.category == category)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)
    if tags:
        query = query.where(Product.tags.any(Tag.name.in_(tags)))
    if search:
        query = query.where(
            or_(
                Product.name.ilike(f"%{search}%"),
                Product.description.ilike(f"%{search}%")
            )
        )
    if created_after:
        query = query.where(Product.created_at >= created_after)
    if created_before:
        query = query.where(Product.created_at <= created_before)
    
    products = await db.execute(query.offset(skip).limit(limit))
    return products.scalars().all()
```

🔍 **Real-World Context**
E-commerce filters, analytics dashboards, admin panels, search engines
