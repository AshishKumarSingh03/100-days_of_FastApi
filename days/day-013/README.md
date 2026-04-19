# Day 013 - FastAPI Router Organization & Modular Architecture

🎯 **Objective**
Master advanced router patterns for building scalable, maintainable API architectures.

📚 **Concepts Covered**
- Router prefixes and tags
- Nested routers
- Router dependencies
- Module organization strategies
- Cross-router communication
- Event handlers in routers

🧠 **Theory**

## Advanced Router Patterns

**Prefix Inheritance:**
```python
# Main app
app.include_router(api_router, prefix="/api")

# API router includes resource routers
api_router.include_router(users_router, prefix="/v1/users")
# Final path: /api/v1/users
```

**Router Dependencies:**
```python
users_router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(get_current_user)]
)
```

All routes in router require authentication.

**Nested Routers:**
```python
# Parent router
from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def root(): ...

# Include in main app
app.include_router(router, prefix="/users")
```

## Organization Strategies

**By Resource:**
```
routers/
├── users.py
├── posts.py
└── comments.py
```

**By Domain:**
```
routers/
├── auth.py
├── admin.py
└── public.py
```

**By Version:**
```
routers/
├── v1/
│   ├── users.py
│   └── posts.py
└── v2/
    └── users.py
```

🔍 **Real-World Context**

Large-scale architecture:
- **Microservices prep**: Easy to extract modules
- **Team ownership**: Different teams own different routers
- **A/B testing**: Route versions side-by-side
- **Deprecation strategy**: Maintain old and new versions
