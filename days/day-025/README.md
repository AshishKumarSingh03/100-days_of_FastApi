# Day 025 - Role-Based Access Control (RBAC)

🎯 **Objective**
Implement role-based authorization to control access based on user roles.

📚 **Concepts Covered**
- Roles and permissions model
- Role hierarchy
- RBAC implementation patterns
- Decorator-based authorization
- Dynamic role checking
- Admin vs User roles

🧠 **Theory**

## RBAC Model

```python
from enum import Enum

class Role(str, Enum):
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"
    GUEST = "guest"

# Role hierarchy (higher can do everything lower can do)
ROLE_HIERARCHY = {
    Role.ADMIN: [Role.ADMIN, Role.MODERATOR, Role.USER, Role.GUEST],
    Role.MODERATOR: [Role.MODERATOR, Role.USER, Role.GUEST],
    Role.USER: [Role.USER, Role.GUEST],
    Role.GUEST: [Role.GUEST]
}
```

## Implementation Pattern

```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    role = Column(String, default=Role.USER)

def require_role(required_role: Role):
    async def dependency(
        current_user: User = Depends(get_current_user)
    ):
        user_role = Role(current_user.role)
        
        if required_role not in ROLE_HIERARCHY.get(user_role, []):
            raise HTTPException(
                status_code=403,
                detail=f"Required role: {required_role.value}"
            )
        
        return current_user
    return dependency

# Usage
@app.delete("/users/{id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(require_role(Role.ADMIN))
):
    # Only admins can access
    pass
```

## Permission Matrix

| Endpoint | Guest | User | Moderator | Admin |
|----------|-------|------|-----------|-------|
| GET /posts | ✅ | ✅ | ✅ | ✅ |
| POST /posts | ❌ | ✅ | ✅ | ✅ |
| DELETE /any_post | ❌ | ❌ | ✅ | ✅ |
| DELETE /users | ❌ | ❌ | ❌ | ✅ |

🔍 **Real-World Context**

RBAC in enterprise:
- **Multi-tenant SaaS**: Organization-specific roles
- **Healthcare**: Doctor, Nurse, Patient, Admin roles
- **E-commerce**: Customer, Vendor, Support, Admin
- **Education**: Student, Teacher, Parent, Admin
- **Finance**: Analyst, Trader, Manager, Compliance
