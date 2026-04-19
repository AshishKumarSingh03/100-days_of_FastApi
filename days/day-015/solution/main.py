"""
Day 015 Solution: Advanced Authentication Patterns
Demonstrates OAuth, API keys, RBAC, and permission-based authorization.
"""

from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader, OAuth2AuthorizationCodeBearer
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any, Set
from datetime import datetime, timedelta
from enum import Enum
import jwt
from functools import wraps

app = FastAPI(
    title="Advanced Authentication Patterns",
    description="OAuth, API Keys, RBAC, and Permission-based Authorization",
    version="1.0.0"
)

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Enums
class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"
    PREMIUM_USER = "premium_user"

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

# Pydantic Models
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)
    role: Role = Role.USER

class UserResponse(UserBase):
    id: int
    role: Role
    is_active: bool
    created_at: datetime
    permissions: Set[Permission]

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class APIKeyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    permissions: List[Permission]

class APIKeyResponse(BaseModel):
    key: str
    name: str
    permissions: List[Permission]
    created_at: datetime
    expires_at: Optional[datetime] = None

class OAuthUserInfo(BaseModel):
    provider: str
    user_id: str
    username: str
    email: str
    name: Optional[str] = None

# Security Schemes
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Mock OAuth Configuration (simplified)
class OAuthProvider:
    def __init__(self, name: str, client_id: str, client_secret: str):
        self.name = name
        self.client_id = client_id
        self.client_secret = client_secret

# Mock OAuth providers
oauth_providers = {
    "github": OAuthProvider("github", "github_client_id", "github_client_secret"),
    "google": OAuthProvider("google", "google_client_id", "google_client_secret")
}

# Mock Databases
users_db = {}
api_keys_db = {}
oauth_users_db = {}
next_user_id = 1
next_api_key_id = 1

# JWT Functions
def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str) -> Dict[str, Any]:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        role: str = payload.get("role")
        
        if username is None or user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
        
        return {"username": username, "user_id": user_id, "role": role}
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )

# User Functions
def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user by ID"""
    return users_db.get(user_id)

def get_user_permissions(user_role: Role) -> Set[Permission]:
    """Get permissions for a role"""
    return ROLE_PERMISSIONS.get(user_role, set())

def has_permission(user_permissions: Set[Permission], required_permission: Permission) -> bool:
    """Check if user has required permission"""
    return required_permission in user_permissions

# Authentication Dependencies
async def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict[str, Any]:
    """Get current user from JWT token"""
    token_data = verify_token(token)
    user = get_user_by_id(token_data["user_id"])
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user["is_active"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    return user

async def get_api_user(api_key: str = Depends(api_key_header)) -> Dict[str, Any]:
    """Get user from API key"""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required"
        )
    
    key_data = api_keys_db.get(api_key)
    if not key_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    # Check if key is expired
    if key_data.get("expires_at") and datetime.utcnow() > key_data["expires_at"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key expired"
        )
    
    user = get_user_by_id(key_data["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

# Authorization Dependencies
def require_permission(permission: Permission):
    """Dependency to require specific permission"""
    async def permission_dependency(
        current_user: Dict[str, Any] = Depends(get_current_user)
    ) -> Dict[str, Any]:
        user_permissions = get_user_permissions(current_user["role"])
        
        if not has_permission(user_permissions, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required: {permission}"
            )
        
        return current_user
    
    return permission_dependency

def require_role(required_role: Role):
    """Dependency to require specific role"""
    async def role_dependency(
        current_user: Dict[str, Any] = Depends(get_current_user)
    ) -> Dict[str, Any]:
        if current_user["role"] != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {required_role}"
            )
        
        return current_user
    
    return role_dependency

# OAuth Endpoints
@app.get("/auth/oauth/{provider}/login")
async def oauth_login(provider: str):
    """Initiate OAuth login"""
    if provider not in oauth_providers:
        raise HTTPException(status_code=404, detail="OAuth provider not found")
    
    # In real app, redirect to provider's authorization URL
    return {
        "message": f"Redirect to {provider} OAuth",
        "provider": provider,
        "auth_url": f"https://{provider}.com/oauth/authorize?client_id={oauth_providers[provider].client_id}"
    }

@app.post("/auth/oauth/{provider}/callback")
async def oauth_callback(provider: str, user_info: OAuthUserInfo):
    """OAuth callback - handle user info from provider"""
    if provider not in oauth_providers:
        raise HTTPException(status_code=404, detail="OAuth provider not found")
    
    # Check if user already exists from this provider
    oauth_key = f"{provider}:{user_info.user_id}"
    
    if oauth_key in oauth_users_db:
        user_id = oauth_users_db[oauth_key]
        user = get_user_by_id(user_id)
    else:
        # Create new user
        global next_user_id
        user = {
            "id": next_user_id,
            "username": user_info.username,
            "email": user_info.email,
            "full_name": user_info.name,
            "role": Role.USER,
            "is_active": True,
            "created_at": datetime.now(),
            "oauth_provider": provider,
            "oauth_user_id": user_info.user_id
        }
        
        users_db[next_user_id] = user
        oauth_users_db[oauth_key] = next_user_id
        next_user_id += 1
    
    # Create access token
    access_token = create_access_token(
        data={
            "sub": user["username"],
            "user_id": user["id"],
            "role": user["role"]
        }
    )
    
    return Token(
        access_token=access_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

# API Key Management
@app.post("/auth/api-keys", response_model=APIKeyResponse)
async def create_api_key(
    key_data: APIKeyCreate,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Create new API key"""
    global next_api_key_id
    
    # Generate API key
    import secrets
    api_key = f"sk-{secrets.token_urlsafe(32)}"
    
    # Validate permissions
    user_permissions = get_user_permissions(current_user["role"])
    for permission in key_data.permissions:
        if permission not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"User doesn't have permission: {permission}"
            )
    
    # Store API key
    key_info = {
        "id": next_api_key_id,
        "key": api_key,
        "name": key_data.name,
        "permissions": key_data.permissions,
        "user_id": current_user["id"],
        "created_at": datetime.now(),
        "expires_at": None
    }
    
    api_keys_db[api_key] = key_info
    next_api_key_id += 1
    
    return APIKeyResponse(
        key=api_key,
        name=key_info["name"],
        permissions=key_info["permissions"],
        created_at=key_info["created_at"]
    )

@app.get("/auth/api-keys")
async def list_api_keys(current_user: Dict[str, Any] = Depends(get_current_user)):
    """List user's API keys"""
    user_keys = [
        {
            "name": key["name"],
            "permissions": key["permissions"],
            "created_at": key["created_at"],
            "expires_at": key["expires_at"]
        }
        for key in api_keys_db.values()
        if key["user_id"] == current_user["id"]
    ]
    
    return {"api_keys": user_keys}

@app.delete("/auth/api-keys/{key_name}")
async def delete_api_key(
    key_name: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Delete API key"""
    keys_to_delete = [
        key for key, key_info in api_keys_db.items()
        if key_info["name"] == key_name and key_info["user_id"] == current_user["id"]
    ]
    
    if not keys_to_delete:
        raise HTTPException(status_code=404, detail="API key not found")
    
    for key in keys_to_delete:
        del api_keys_db[key]
    
    return {"message": f"API key '{key_name}' deleted"}

# Protected Endpoints with Different Auth Methods

# JWT Authentication
@app.get("/users/me", response_model=UserResponse)
async def get_user_profile_jwt(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get user profile (JWT auth)"""
    user_permissions = get_user_permissions(current_user["role"])
    
    return UserResponse(
        id=current_user["id"],
        username=current_user["username"],
        email=current_user["email"],
        full_name=current_user["full_name"],
        role=current_user["role"],
        is_active=current_user["is_active"],
        created_at=current_user["created_at"],
        permissions=user_permissions
    )

# API Key Authentication
@app.get("/api/profile", response_model=UserResponse)
async def get_user_profile_api_key(api_user: Dict[str, Any] = Depends(get_api_user)):
    """Get user profile (API key auth)"""
    user_permissions = get_user_permissions(api_user["role"])
    
    return UserResponse(
        id=api_user["id"],
        username=api_user["username"],
        email=api_user["email"],
        full_name=api_user["full_name"],
        role=api_user["role"],
        is_active=api_user["is_active"],
        created_at=api_user["created_at"],
        permissions=user_permissions
    )

# Permission-based endpoints
@app.get("/posts")
async def read_posts(
    current_user: Dict[str, Any] = Depends(require_permission(Permission.READ_POSTS))
):
    """Read posts (requires read:posts permission)"""
    return {"message": "Posts list", "user": current_user["username"]}

@app.post("/posts")
async def create_post(
    current_user: Dict[str, Any] = Depends(require_permission(Permission.WRITE_POSTS))
):
    """Create post (requires write:posts permission)"""
    return {"message": "Post created", "user": current_user["username"]}

@app.delete("/posts/{post_id}")
async def delete_post(
    post_id: int,
    current_user: Dict[str, Any] = Depends(require_permission(Permission.DELETE_POSTS))
):
    """Delete post (requires delete:posts permission)"""
    return {"message": f"Post {post_id} deleted", "user": current_user["username"]}

# Role-based endpoints
@app.get("/admin/users")
async def list_users_admin(
    current_user: Dict[str, Any] = Depends(require_role(Role.ADMIN))
):
    """Admin only: List all users"""
    return {
        "users": list(users_db.values()),
        "total": len(users_db),
        "admin": current_user["username"]
    }

@app.get("/moderator/dashboard")
async def moderator_dashboard(
    current_user: Dict[str, Any] = Depends(require_role(Role.MODERATOR))
):
    """Moderator only dashboard"""
    return {
        "message": "Moderator dashboard",
        "moderator": current_user["username"],
        "permissions": list(get_user_permissions(current_user["role"]))
    }

@app.get("/premium/content")
async def premium_content(
    current_user: Dict[str, Any] = Depends(require_permission(Permission.ACCESS_PREMIUM))
):
    """Premium content (requires premium access)"""
    return {
        "message": "Premium content",
        "user": current_user["username"],
        "access_level": "premium"
    }

# Multiple auth methods
@app.get("/data")
async def get_data(
    request: Request,
    jwt_user: Optional[Dict[str, Any]] = Depends(get_current_user),
    api_user: Optional[Dict[str, Any]] = Depends(get_api_user)
):
    """Endpoint that accepts both JWT and API key auth"""
    auth_header = request.headers.get("authorization", "")
    
    if auth_header.startswith("Bearer "):
        if not jwt_user:
            raise HTTPException(status_code=401, detail="Invalid JWT token")
        user = jwt_user
        auth_method = "JWT"
    elif request.headers.get("x-api-key"):
        if not api_user:
            raise HTTPException(status_code=401, detail="Invalid API key")
        user = api_user
        auth_method = "API Key"
    else:
        raise HTTPException(status_code=401, detail="No authentication provided")
    
    return {
        "message": "Data accessed successfully",
        "user": user["username"],
        "auth_method": auth_method,
        "role": user["role"]
    }

# Utility endpoints
@app.get("/auth/permissions")
async def list_permissions():
    """List all available permissions"""
    return {
        "permissions": [perm.value for perm in Permission],
        "roles": [role.value for role in Role]
    }

@app.get("/auth/role-permissions")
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
        "message": "Advanced Authentication Patterns",
        "features": [
            "OAuth provider integration",
            "API key authentication",
            "Role-based access control (RBAC)",
            "Permission-based authorization",
            "Multiple auth methods"
        ],
        "endpoints": {
            "oauth": "/auth/oauth/{provider}/login",
            "api_keys": "/auth/api-keys",
            "jwt_protected": "/users/me",
            "api_key_protected": "/api/profile",
            "permission_based": "/posts, /premium/content",
            "role_based": "/admin/users, /moderator/dashboard"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
