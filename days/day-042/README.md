# Day 042 - Pagination Implementation

🎯 **Objective**
Implement efficient pagination strategies for large datasets.

📚 **Concepts Covered**
- Offset-based pagination
- Cursor-based pagination
- Keyset pagination
- Performance considerations
- Metadata (total count, has_next, etc.)
- Client-friendly response format

## Implementation

```python
from fastapi import FastAPI, Query
from typing import List

app = FastAPI()

# Offset-based pagination
@app.get("/items")
async def get_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100)
):
    items = await db.query(Item).offset(skip).limit(limit).all()
    
    total = await db.query(Item).count()
    has_more = skip + limit < total
    
    return {
        "data": items,
        "pagination": {
            "skip": skip,
            "limit": limit,
            "total": total,
            "has_more": has_more,
            "next_skip": skip + limit if has_more else None
        }
    }

# Cursor-based pagination (better for large datasets)
@app.get("/posts")
async def get_posts(
    cursor: str | None = None,
    limit: int = Query(20, ge=1, le=100)
):
    query = select(Post).limit(limit + 1)
    
    if cursor:
        # Decode cursor (e.g., last seen ID)
        last_id = decode_cursor(cursor)
        query = query.where(Post.id > last_id)
    
    posts = await db.execute(query)
    posts = posts.scalars().all()
    
    has_next = len(posts) > limit
    if has_next:
        posts = posts[:-1]
    
    next_cursor = encode_cursor(posts[-1].id) if posts else None
    
    return {
        "data": posts,
        "pagination": {
            "cursor": next_cursor,
            "has_next": has_next
        }
    }
```

🔍 **Real-World Context**
Social media feeds, e-commerce product lists, search results, admin dashboards
