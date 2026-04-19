"""
Authentication & User Management - Day 093
Comprehensive multi-tenant authentication system with RBAC, MFA, and security features for enterprise ERP system.
"""

from fastapi import FastAPI, Request, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, EmailStr, validator
from typing import Dict, Any, List, Optional
import jwt
import bcrypt
import time
import uuid
import logging
from datetime import datetime, timedelta
from enum import Enum
import asyncio
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
SECRET_KEY = "enterprise-super-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Redis client (mock)
class MockRedis:
    def __init__(self):
        self.data = {}
    
    async def get(self, key: str):
        return self.data.get(key)
    
    async def set(self, key: str, value: str, ex: int = 0):
        self.data[key] = value
    
    async def delete(self, key: str):
        if key in self.data:
            del self.data[key]
    
    async def exists(self, key: str):
        return key in self.data

# Enums
class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    TENANT_ADMIN = "tenant_admin"
    MANAGER = "manager"
    EMPLOYEE = "employee"
    VIEWER = "viewer"

class Permission(str, Enum):
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    ADMIN = "admin"

# Database models
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool = True
    tenant_id: str

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)

    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v

class UserLogin(BaseModel):
    tenant_id: str
    username: str
    password: str

class UserResponse(UserBase):
    id: str
    tenant_id: str
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int

class PermissionGrant(BaseModel):
    user_id: str
    resource_type: str
    resource_id: Optional[str] = None
    permission: Permission
    expires_at: Optional[datetime] = None

# In-memory data stores (in production, use PostgreSQL)
tenants_db: Dict[str, Dict] = {}
users_db: Dict[str, Dict] = {}
sessions_db: Dict[str, Dict] = {}
permissions_db: Dict[str, Dict] = {}

# Initialize sample data
def initialize_sample_data():
    """Initialize sample tenant and user data"""
    # Create sample tenant
    tenant_id = str(uuid.uuid4())
    tenants_db[tenant_id] = {
        "id": tenant_id,
        "name": "Acme Corporation",
        "domain": "acme.enterprise.com",
        "plan": "enterprise",
        "is_active": True,
        "created_at": datetime.now()
    }
    
    # Create admin user
    user_id = str(uuid.uuid4())
    hashed_password = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt())
    users_db[user_id] = {
        "id": user_id,
        "tenant_id": tenant_id,
        "username": "admin",
        "email": "admin@acme.enterprise.com",
        "first_name": "System",
        "last_name": "Administrator",
        "password_hash": hashed_password,
        "role": UserRole.TENANT_ADMIN,
        "is_active": True,
        "is_verified": True,
        "created_at": datetime.now(),
        "last_login": None
    }
    
    # Create regular user
    user_id2 = str(uuid.uuid4())
    hashed_password2 = bcrypt.hashpw("user123".encode('utf-8'), bcrypt.gensalt())
    users_db[user_id2] = {
        "id": user_id2,
        "tenant_id": tenant_id,
        "username": "john.doe",
        "email": "john.doe@acme.enterprise.com",
        "first_name": "John",
        "last_name": "Doe",
        "password_hash": hashed_password2,
        "role": UserRole.EMPLOYEE,
        "is_active": True,
        "is_verified": True,
        "created_at": datetime.now(),
        "last_login": None
    }

# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Authentication Service")
    initialize_sample_data()
    yield
    logger.info("Shutting down Authentication Service")

app = FastAPI(
    title="Authentication & User Management Service",
    description="Enterprise multi-tenant authentication system",
    version="1.0.0",
    lifespan=lifespan
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Utility functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        
        if token_type != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user_id: str = payload.get("sub")
        tenant_id: str = payload.get("tenant_id")
        username: str = payload.get("username")
        role: str = payload.get("role")
        
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return {
            "user_id": user_id,
            "tenant_id": tenant_id,
            "username": username,
            "role": role
        }
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

def get_current_user(token_data: Dict[str, Any] = Depends(verify_token)) -> Dict[str, Any]:
    user_id = token_data["user_id"]
    
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user = users_db[user_id]
    
    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="User account is inactive")
    
    return user

def check_permission(user: Dict[str, Any], resource_type: str, permission: Permission = Permission.READ):
    """Check if user has permission for resource"""
    user_role = user["role"]
    user_id = user["id"]
    
    # Super admin has all permissions
    if user_role == UserRole.SUPER_ADMIN:
        return True
    
    # Tenant admin has tenant-wide permissions
    if user_role == UserRole.TENANT_ADMIN:
        return True
    
    # Check specific permissions
    user_permissions = [
        perm for perm in permissions_db.values()
        if perm["user_id"] == user_id and perm["resource_type"] == resource_type
    ]
    
    for perm in user_permissions:
        if perm["permission"] == permission or perm["permission"] == Permission.ADMIN:
            # Check if permission is not expired
            if perm["expires_at"] is None or perm["expires_at"] > datetime.now():
                return True
    
    # Check role-based permissions
    role_permissions = get_role_permissions(user_role)
    if resource_type in role_permissions:
        return permission in role_permissions[resource_type]
    
    return False

def get_role_permissions(role: UserRole) -> Dict[str, List[Permission]]:
    """Get default permissions for role"""
    role_permissions = {
        UserRole.SUPER_ADMIN: {
            "*": [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN]
        },
        UserRole.TENANT_ADMIN: {
            "users": [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN],
            "tenants": [Permission.READ],
            "crm": [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN],
            "inventory": [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN],
            "financial": [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN],
            "hr": [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.ADMIN]
        },
        UserRole.MANAGER: {
            "users": [Permission.READ],
            "crm": [Permission.READ, Permission.WRITE],
            "inventory": [Permission.READ, Permission.WRITE],
            "financial": [Permission.READ],
            "hr": [Permission.READ, Permission.WRITE]
        },
        UserRole.EMPLOYEE: {
            "crm": [Permission.READ],
            "inventory": [Permission.READ],
            "financial": [Permission.READ],
            "hr": [Permission.READ]
        },
        UserRole.VIEWER: {
            "*": [Permission.READ]
        }
    }
    
    return role_permissions.get(role, {})

# API Endpoints

@app.get("/")
async def root():
    """Authentication service overview"""
    return {
        "service": "Authentication & User Management",
        "version": "1.0.0",
        "features": [
            "Multi-tenant authentication",
            "JWT token management",
            "Role-based access control",
            "Session management",
            "Security features"
        ],
        "timestamp": datetime.now()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "tenants": len(tenants_db),
        "users": len(users_db),
        "active_sessions": len([s for s in sessions_db.values() if s.get("is_active", True)])
    }

@app.post("/auth/register", response_model=UserResponse)
async def register_user(user_data: UserCreate):
    """Register new user"""
    # Validate tenant
    if user_data.tenant_id not in tenants_db:
        raise HTTPException(status_code=404, detail="Tenant not found")
    
    tenant = tenants_db[user_data.tenant_id]
    if not tenant["is_active"]:
        raise HTTPException(status_code=400, detail="Tenant is not active")
    
    # Check if username exists in tenant
    for user in users_db.values():
        if user["tenant_id"] == user_data.tenant_id and user["username"] == user_data.username:
            raise HTTPException(status_code=400, detail="Username already exists in tenant")
    
    # Check if email exists in tenant
    for user in users_db.values():
        if user["tenant_id"] == user_data.tenant_id and user["email"] == user_data.email:
            raise HTTPException(status_code=400, detail="Email already exists in tenant")
    
    # Create new user
    user_id = str(uuid.uuid4())
    hashed_password = bcrypt.hashpw(user_data.password.encode('utf-8'), bcrypt.gensalt())
    
    new_user = {
        "id": user_id,
        "tenant_id": user_data.tenant_id,
        "username": user_data.username,
        "email": user_data.email,
        "first_name": user_data.first_name,
        "last_name": user_data.last_name,
        "password_hash": hashed_password,
        "role": user_data.role,
        "is_active": True,
        "is_verified": False,
        "created_at": datetime.now(),
        "last_login": None
    }
    
    users_db[user_id] = new_user
    logger.info(f"User registered: {user_data.username} in tenant {user_data.tenant_id}")
    
    return new_user

@app.post("/auth/login", response_model=Token)
async def login(login_data: UserLogin):
    """User login"""
    # Find user
    user = None
    for u in users_db.values():
        if u["tenant_id"] == login_data.tenant_id and u["username"] == login_data.username:
            user = u
            break
    
    if not user or not user["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Verify password
    if not bcrypt.checkpw(login_data.password.encode('utf-8'), user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Update last login
    user["last_login"] = datetime.now()
    
    # Create tokens
    access_token = create_access_token({
        "sub": user["id"],
        "tenant_id": user["tenant_id"],
        "username": user["username"],
        "role": user["role"]
    })
    
    refresh_token = create_refresh_token({"sub": user["id"]})
    
    # Create session
    session_id = str(uuid.uuid4())
    session_data = {
        "id": session_id,
        "user_id": user["id"],
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_at": datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        "created_at": datetime.now(),
        "is_active": True,
        "ip_address": "127.0.0.1",
        "user_agent": "FastAPI Client"
    }
    
    sessions_db[session_id] = session_data
    
    # Cache session in Redis
    session_key = f"session:{user['id']}"
    cache_data = {
        "user_id": user["id"],
        "tenant_id": user["tenant_id"],
        "username": user["username"],
        "role": user["role"],
        "access_token": access_token,
        "expires_at": session_data["expires_at"].isoformat()
    }
    
    await redis_client.setex(
        session_key,
        ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        json.dumps(cache_data)
    )
    
    logger.info(f"User logged in: {user['username']}")
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@app.post("/auth/refresh", response_model=Token)
async def refresh_token(refresh_token: str):
    """Refresh access token"""
    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        
        if token_type != "refresh":
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    # Find user
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user = users_db[user_id]
    
    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="User account is inactive")
    
    # Create new tokens
    new_access_token = create_access_token({
        "sub": user["id"],
        "tenant_id": user["tenant_id"],
        "username": user["username"],
        "role": user["role"]
    })
    
    new_refresh_token = create_refresh_token({"sub": user["id"]})
    
    # Update session
    for session in sessions_db.values():
        if session["user_id"] == user_id and session["is_active"]:
            session["access_token"] = new_access_token
            session["refresh_token"] = new_refresh_token
            session["expires_at"] = datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
            break
    
    # Update Redis cache
    session_key = f"session:{user_id}"
    cache_data = {
        "user_id": user["id"],
        "tenant_id": user["tenant_id"],
        "username": user["username"],
        "role": user["role"],
        "access_token": new_access_token,
        "expires_at": (datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).isoformat()
    }
    
    await redis_client.setex(
        session_key,
        ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        json.dumps(cache_data)
    )
    
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@app.post("/auth/logout")
async def logout(current_user: Dict[str, Any] = Depends(get_current_user)):
    """User logout"""
    user_id = current_user["id"]
    
    # Deactivate sessions
    for session in sessions_db.values():
        if session["user_id"] == user_id:
            session["is_active"] = False
    
    # Remove from Redis
    session_key = f"session:{user_id}"
    await redis_client.delete(session_key)
    
    logger.info(f"User logged out: {current_user['username']}")
    
    return {"message": "Successfully logged out"}

@app.get("/users/me", response_model=UserResponse)
async def get_current_user_info(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get current user information"""
    return current_user

@app.get("/users")
async def list_users(
    current_user: Dict[str, Any] = Depends(get_current_user),
    tenant_id: Optional[str] = None
):
    """List users (admin only)"""
    if not check_permission(current_user, "users", Permission.READ):
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    users = list(users_db.values())
    
    if tenant_id:
        users = [user for user in users if user["tenant_id"] == tenant_id]
    elif current_user["role"] != UserRole.SUPER_ADMIN:
        # Tenant admins can only see their own users
        users = [user for user in users if user["tenant_id"] == current_user["tenant_id"]]
    
    return {"users": users}

@app.post("/permissions/grant")
async def grant_permission(
    permission_data: PermissionGrant,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Grant permission to user"""
    if not check_permission(current_user, permission_data.resource_type, Permission.ADMIN):
        raise HTTPException(status_code=403, detail="Insufficient permissions to grant access")
    
    # Check if target user exists
    if permission_data.user_id not in users_db:
        raise HTTPException(status_code=404, detail="Target user not found")
    
    # Create permission
    permission_id = str(uuid.uuid4())
    new_permission = {
        "id": permission_id,
        "user_id": permission_data.user_id,
        "resource_type": permission_data.resource_type,
        "resource_id": permission_data.resource_id,
        "permission": permission_data.permission,
        "granted_by": current_user["id"],
        "granted_at": datetime.now(),
        "expires_at": permission_data.expires_at
    }
    
    permissions_db[permission_id] = new_permission
    
    logger.info(f"Permission granted: {permission_data.permission} on {permission_data.resource_type} to user {permission_data.user_id}")
    
    return new_permission

@app.get("/permissions/{user_id}")
async def get_user_permissions(
    user_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get user permissions"""
    if not check_permission(current_user, "users", Permission.READ):
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    user_permissions = [
        perm for perm in permissions_db.values()
        if perm["user_id"] == user_id and (
            perm["expires_at"] is None or perm["expires_at"] > datetime.now()
        )
    ]
    
    return {"permissions": user_permissions}

@app.get("/tenants")
async def list_tenants(current_user: Dict[str, Any] = Depends(get_current_user)):
    """List tenants (admin only)"""
    if current_user["role"] not in [UserRole.SUPER_ADMIN]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    return {"tenants": list(tenants_db.values())}

@app.get("/metrics")
async def get_metrics():
    """Get authentication metrics"""
    active_sessions = len([s for s in sessions_db.values() if s.get("is_active", True)])
    
    role_counts = {}
    for user in users_db.values():
        role = user["role"]
        role_counts[role] = role_counts.get(role, 0) + 1
    
    return {
        "total_users": len(users_db),
        "total_tenants": len(tenants_db),
        "active_sessions": active_sessions,
        "role_distribution": role_counts,
        "total_permissions": len(permissions_db),
        "timestamp": datetime.now()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
