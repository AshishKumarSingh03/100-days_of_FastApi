# Day 026 - Permission-Based Authorization

🎯 **Objective**
Implement fine-grained permission system for granular access control beyond simple roles.

📚 **Concepts Covered**
- Permissions vs Roles
- Permission strings and patterns
- Resource-based permissions
- Dynamic permission checking
- Combining roles and permissions
- ACL (Access Control Lists)

🧠 **Theory**

## Permission System Design

**Role-Based:** "Admin can delete posts"  
**Permission-Based:** "User has 'posts:delete' permission"

```python
class Permission(str, Enum):
    # Posts
    POSTS_CREATE = "posts:create"
    POSTS_READ = "posts:read"
    POSTS_UPDATE = "posts:update"
    POSTS_DELETE = "posts:delete"
    
    # Users
    USERS_CREATE = "users:create"
    USERS_READ = "users:read"
    USERS_UPDATE = "users:update"
    USERS_DELETE = "users:delete"
    
    # Admin
    ADMIN_ACCESS = "admin:access"
```

## Implementation Pattern

```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    role = Column(String, default=Role.USER)
    
    # Many-to-many with permissions
    permissions = relationship("Permission", secondary="user_permissions")

def require_permission(permission: Permission):
    async def dependency(
        current_user: User = Depends(get_current_user)
    ):
        if permission not in current_user.permissions:
            raise HTTPException(403, f"Missing permission: {permission}")
        return current_user
    return dependency

# Usage
@app.post("/posts/")
async def create_post(
    post: PostCreate,
    user: User = Depends(require_permission(Permission.POSTS_CREATE))
):
    pass
```

## Role-Permission Mapping

```python
ROLE_PERMISSIONS = {
    Role.ADMIN: [
        Permission.POSTS_CREATE,
        Permission.POSTS_READ,
        Permission.POSTS_UPDATE,
        Permission.POSTS_DELETE,
        Permission.USERS_CREATE,
        Permission.USERS_READ,
        Permission.USERS_UPDATE,
        Permission.USERS_DELETE,
        Permission.ADMIN_ACCESS
    ],
    Role.MODERATOR: [
        Permission.POSTS_CREATE,
        Permission.POSTS_READ,
        Permission.POSTS_UPDATE,
        Permission.POSTS_DELETE
    ],
    Role.USER: [
        Permission.POSTS_CREATE,
        Permission.POSTS_READ
    ]
}
```

🔍 **Real-World Context**

Permission systems in production:
- **GitHub**: Repository-level permissions (read/write/admin)
- **AWS IAM**: Policy-based permissions
- **Salesforce**: Object and field-level security
- **Google Docs**: Document-specific sharing
- **Jira**: Project and issue-level permissions
