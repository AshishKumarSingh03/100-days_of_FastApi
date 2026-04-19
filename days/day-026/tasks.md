# Day 026 - Tasks

## Task 1: Create Permission Model

Define permissions:

1. Create Permission enum
2. Add many-to-many relationship User↔Permission
3. Create migration
4. Seed initial permissions

---

## Task 2: Implement Permission Checker

Build dependency:

```python
class PermissionChecker:
    def __init__(self, required_permissions: List[Permission]):
        self.required_permissions = required_permissions
    
    async def __call__(
        self,
        current_user: User = Depends(get_current_user)
    ):
        user_perms = set(current_user.permissions)
        required = set(self.required_permissions)
        
        if not required.issubset(user_perms):
            missing = required - user_perms
            raise HTTPException(
                status_code=403,
                detail=f"Missing permissions: {missing}"
            )
        
        return current_user
```

---

## Task 3: Protect Routes with Permissions

Add permission checks:

```python
@router.post("/")
async def create_post(
    post: PostCreate,
    user: User = Depends(
        PermissionChecker([Permission.POSTS_CREATE])
    )
):
    pass

@router.delete("/{id}")
async def delete_post(
    post_id: int,
    user: User = Depends(
        PermissionChecker([Permission.POSTS_DELETE])
    )
):
    pass
```

---

## Task 4: Combine Roles + Permissions

Hybrid approach:

```python
async def check_role_or_permission(
    role: Role,
    permission: Permission,
    current_user: User = Depends(get_current_user)
):
    # Check if user has role OR permission
    if current_user.role == role:
        return current_user
    
    if permission in current_user.permissions:
        return current_user
    
    raise HTTPException(403, "Insufficient access")

# Usage
@router.get("/analytics")
async def get_analytics(
    user: User = Depends(
        check_role_or_permission(Role.ADMIN, Permission.ANALYTICS_VIEW)
    )
):
    pass
```

---

## Task 5: Test Permission System

Verify granular access:

1. User with only read permission → Can't write
2. User with specific permission → Can access that resource
3. Remove permission → Access revoked immediately
4. Combine multiple permissions

---

## 🧪 Assignment

Build **Granular Permission System**:

**Requirements:**
- Define 10+ permissions across resources
- Assign permissions to roles
- Allow custom permission grants
- Permission inheritance (update implies read)
- Audit permission usage

**Resources to protect:**
- Posts: CRUD
- Comments: CRUD
- Users: Read, Update, Delete
- Settings: View, Edit
- Reports: Generate, Export

---

## 🚀 Advanced Challenge

1. **Resource Ownership**: Owners get extra permissions
2. **Team Permissions**: Inherit from team membership
3. **Conditional Permissions**: Time/location-based
4. **Permission Delegation**: Temporarily grant to others

**Next Day:** OAuth2 Integration
