# Day 007 - Project Structure & Modularization

🎯 **Objective**
Learn to structure FastAPI applications for scalability, maintainability, and team collaboration using modular architecture patterns.

📚 **Concepts Covered**
- Monolithic vs modular structure
- APIRouter for modular endpoints
- Separation of concerns (routers, services, models)
- Package organization
- Import strategies
- Circular dependency prevention

🧠 **Theory**

## Why Modular Structure?

**Small Project (Monolithic):**
```
main.py
models.py
schemas.py
```

Works for 1-2 files, becomes unmanageable at 10+ files.

**Large Project (Modular):**
```
app/
├── main.py
├── routers/
│   ├── users.py
│   └── posts.py
├── services/
│   ├── user_service.py
│   └── post_service.py
├── models/
│   └── user.py
└── schemas/
    └── user.py
```

Each module has single responsibility.

## APIRouter Pattern

```python
# routers/users.py
from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/")
async def get_users(): ...

# main.py
from routers import users
app.include_router(users.router)
```

Benefits:
- Separate files for each resource
- Automatic tag grouping in docs
- Prefix defined once
- Team members can work on different routers

## Service Layer Pattern

```python
# services/user_service.py
class UserService:
    def __init__(self, db):
        self.db = db
    
    async def get_user(self, user_id: int):
        # Business logic here
        pass

# routers/users.py
@router.get("/{user_id}")
async def get_user(
    user_id: int,
    service: UserService = Depends()
):
    return await service.get_user(user_id)
```

Separates business logic from HTTP layer.

🔍 **Real-World Context**

Production projects use modular structure for:
- **Team Collaboration**: Different developers own different modules
- **Testing**: Test each module independently
- **Scaling**: Extract modules to microservices when needed
- **Maintenance**: Find code quickly by convention

Common patterns:
- Domain-driven design (organize by business domain)
- Layer-based (routers, services, repositories)
- Hybrid approach (most common)
