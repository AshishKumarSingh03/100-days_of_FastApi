"""
Example 1: Role-Based Access Control (RBAC)
Demonstrates comprehensive role and permission management.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel, Field
from typing import List, Set, Dict, Any
from enum import Enum

app = FastAPI(title="RBAC System")

# Enums
class Role(str, Enum):
    ADMIN = "admin"
    MODERATOR = "moderator"
    PREMIUM_USER = "premium_user"
    USER = "user"

class Permission(str, Enum):
    READ_USERS = "read:users"
    WRITE_USERS = "write:users"
    DELETE_USERS = "delete:users"
    READ_POSTS = "read:posts"
    WRITE_POSTS = "write:posts"
    DELETE_POSTS = "delete:posts"
    MANAGE_SYSTEM = "manage:system"
    ACCESS_PREMIUM = "access:premium"

# Role-Permission Mapping
ROLE_PERMISSIONS = {
    Role.ADMIN: {
        Permission.READ_USERS,
        Permission.WRITE_USERS,
        Permission.DELETE_USERS,
        Permission.READ_POSTS,
        Permission.WRITE_POSTS,
        Permission.DELETE_POSTS,
        Permission.MANAGE_SYSTEM,
        Permission.ACCESS_PREMIUM
    },
    Role.MODERATOR: {
        Permission.READ_USERS,
        Permission.READ_POSTS,
        Permission.WRITE_POSTS,
        Permission.DELETE_POSTS,
        Permission.ACCESS_PREMIUM
    },
    Role.PREMIUM_USER: {
        Permission.READ_POSTS,
        Permission.WRITE_POSTS,
        Permission.ACCESS_PREMIUM
    },
    Role.USER: {
        Permission.READ_POSTS,
        Permission.WRITE_POSTS
    }
}

# Models
class User(BaseModel):
    id: int
    username: str
    role: Role
    is_active: bool = True

class UserResponse(BaseModel):
    id: int
    username: str
    role: Role
    permissions: List[str]

# Mock database
users_db = {
    1: {"id": 1, "username": "admin", "role": Role.ADMIN, "is_active": True},
    2: {"id": 2, "username": "moderator", "role": Role.MODERATOR, "is_active": True},
    3: {"id": 3, "username": "premium", "role": Role.PREMIUM_USER, "is_active": True},
    4: {"id": 4, "username": "user", "role": Role.USER, "is_active": True},
    5: {"id": 5, "username": "inactive", "role": Role.USER, "is_active": False}
}

# Helper functions
def get_user_permissions(user_role: Role) -> Set[Permission]:
    """Get permissions for a role"""
    return ROLE_PERMISSIONS.get(user_role, set())

def has_permission(user_permissions: Set[Permission], required_permission: Permission) -> bool:
    """Check if user has required permission"""
    return required_permission in user_permissions

# Mock authentication (in real app, use JWT)
def get_current_user(user_id: int) -> User:
    """Mock authentication - get user by ID"""
    user_data = users_db.get(user_id)
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user_data["is_active"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    return User(**user_data)

# Authorization dependencies
def require_permission(permission: Permission):
    """Dependency to require specific permission"""
    def permission_dependency(user_id: int):
        user = get_current_user(user_id)
        user_permissions = get_user_permissions(user.role)
        
        if not has_permission(user_permissions, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required: {permission}"
            )
        
        return user
    
    return permission_dependency

def require_role(required_role: Role):
    """Dependency to require specific role"""
    def role_dependency(user_id: int):
        user = get_current_user(user_id)
        
        if user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {required_role}"
            )
        
        return user
    
    return role_dependency

# Protected endpoints with RBAC
@app.get("/users", response_model=List[UserResponse])
async def list_users(current_user: User = Depends(require_permission(Permission.READ_USERS))):
    """List users (requires read:users permission)"""
    users = []
    for user_data in users_db.values():
        if user_data["is_active"]:
            permissions = get_user_permissions(user_data["role"])
            users.append(UserResponse(
                id=user_data["id"],
                username=user_data["username"],
                role=user_data["role"],
                permissions=[p.value for p in permissions]
            ))
    
    return users

@app.post("/users", response_model=UserResponse)
async def create_user(current_user: User = Depends(require_permission(Permission.WRITE_USERS))):
    """Create user (requires write:users permission)"""
    # Mock user creation
    new_user_id = max(users_db.keys()) + 1
    new_user = {
        "id": new_user_id,
        "username": f"new_user_{new_user_id}",
        "role": Role.USER,
        "is_active": True
    }
    users_db[new_user_id] = new_user
    
    permissions = get_user_permissions(new_user["role"])
    return UserResponse(
        id=new_user["id"],
        username=new_user["username"],
        role=new_user["role"],
        permissions=[p.value for p in permissions]
    )

@app.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(require_permission(Permission.DELETE_USERS))
):
    """Delete user (requires delete:users permission)"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    
    del users_db[user_id]
    return {"message": f"User {user_id} deleted"}

@app.get("/posts")
async def read_posts(current_user: User = Depends(require_permission(Permission.READ_POSTS))):
    """Read posts (requires read:posts permission)"""
    return {"message": "Posts list", "user": current_user.username}

@app.post("/posts")
async def create_post(current_user: User = Depends(require_permission(Permission.WRITE_POSTS))):
    """Create post (requires write:posts permission)"""
    return {"message": "Post created", "user": current_user.username}

@app.delete("/posts/{post_id}")
async def delete_post(
    post_id: int,
    current_user: User = Depends(require_permission(Permission.DELETE_POSTS))
):
    """Delete post (requires delete:posts permission)"""
    return {"message": f"Post {post_id} deleted", "user": current_user.username}

@app.get("/admin/system")
async def system_admin(current_user: User = Depends(require_permission(Permission.MANAGE_SYSTEM))):
    """System admin (requires manage:system permission)"""
    return {
        "message": "System administration",
        "admin": current_user.username,
        "total_users": len(users_db),
        "active_users": sum(1 for u in users_db.values() if u["is_active"])
    }

@app.get("/premium/content")
async def premium_content(current_user: User = Depends(require_permission(Permission.ACCESS_PREMIUM))):
    """Premium content (requires access:premium permission)"""
    return {
        "message": "Premium content",
        "user": current_user.username,
        "access_level": "premium"
    }

# Role-specific endpoints
@app.get("/admin/dashboard")
async def admin_dashboard(current_user: User = Depends(require_role(Role.ADMIN))):
    """Admin only dashboard"""
    return {
        "message": "Admin dashboard",
        "admin": current_user.username,
        "role": current_user.role,
        "permissions": [p.value for p in get_user_permissions(current_user.role)]
    }

@app.get("/moderator/dashboard")
async def moderator_dashboard(current_user: User = Depends(require_role(Role.MODERATOR))):
    """Moderator only dashboard"""
    return {
        "message": "Moderator dashboard",
        "moderator": current_user.username,
        "role": current_user.role,
        "permissions": [p.value for p in get_user_permissions(current_user.role)]
    }

# User profile (any authenticated user)
@app.get("/users/me", response_model=UserResponse)
async def get_user_profile(user_id: int):
    """Get user profile (any authenticated user)"""
    user = get_current_user(user_id)
    permissions = get_user_permissions(user.role)
    
    return UserResponse(
        id=user.id,
        username=user.username,
        role=user.role,
        permissions=[p.value for p in permissions]
    )

# Utility endpoints
@app.get("/permissions")
async def list_permissions():
    """List all available permissions"""
    return {
        "permissions": [perm.value for perm in Permission],
        "total": len(Permission)
    }

@app.get("/roles")
async def list_roles():
    """List all available roles"""
    return {
        "roles": [role.value for role in Role],
        "total": len(Role)
    }

@app.get("/role-permissions")
async def list_role_permissions():
    """List permissions for each role"""
    return {
        role.value: [perm.value for perm in perms]
        for role, perms in ROLE_PERMISSIONS.items()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "RBAC System",
        "features": [
            "Role-based access control",
            "Permission-based authorization",
            "Hierarchical permissions",
            "Role-specific endpoints"
        ],
        "usage": "Add ?user_id=X to any endpoint to simulate authentication",
        "test_users": {
            "admin": "user_id=1 (all permissions)",
            "moderator": "user_id=2 (moderate permissions)",
            "premium": "user_id=3 (premium user)",
            "user": "user_id=4 (basic user)",
            "inactive": "user_id=5 (inactive - will fail)"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
