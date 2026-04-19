# Day 025 - Tasks

## Task 1: Create Role Enum

Define roles:

1. Add Role enum to models
2. Add role field to User model
3. Set default role to USER
4. Create migration

---

## Task 2: Implement Role Checker

Build dependency:

```python
class RoleChecker:
    def __init__(self, allowed_roles: List[Role]):
        self.allowed_roles = allowed_roles
    
    async def __call__(
        self, 
        current_user: User = Depends(get_current_user)
    ):
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Not enough permissions"
            )
        return current_user

# Usage
@router.get("/admin")
async def admin_panel(
    user: User = Depends(RoleChecker([Role.ADMIN]))
):
    return {"message": f"Welcome admin {user.email}"}
```

---

## Task 3: Protect Routes by Role

Add role-based protection:

```python
# User-only routes
@router.get("/profile")
async def profile(
    user: User = Depends(RoleChecker([Role.USER, Role.MODERATOR, Role.ADMIN]))
):
    return user

# Moderator routes
@router.delete("/posts/{id}")
async def delete_post(
    post_id: int,
    user: User = Depends(RoleChecker([Role.MODERATOR, Role.ADMIN]))
):
    pass

# Admin routes
@router.delete("/users/{id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(RoleChecker([Role.ADMIN]))
):
    pass
```

---

## Task 4: Create Admin Endpoints

Build admin functionality:

1. List all users
2. Change user role
3. Deactivate users
4. View system stats

All protected with admin role requirement.

---

## Task 5: Test Role System

Verify access control:

1. Login as regular user → Try admin endpoint → Denied
2. Promote user to moderator → Can moderate posts
3. Promote to admin → Full access
4. Demote back → Access removed

---

## 🧪 Assignment

Build **Complete RBAC System**:

**Requirements:**
- Four roles: Guest, User, Moderator, Admin
- Role hierarchy enforced
- All endpoints protected appropriately
- Admin panel for role management
- Audit log of role changes

**Test Matrix:**
- Each role tested against all endpoints
- Verify correct access granted/denied
- Role changes take effect immediately

---

## 🚀 Advanced Challenge

1. **Custom Roles**: Allow orgs to define custom roles
2. **Temporary Roles**: Time-limited elevated access
3. **Role Inheritance**: Group-based role assignment
4. **Permission Bits**: Fine-grained permission flags

**Next Day:** Permission-Based Authorization
