"""
Day 029 Solution: Advanced Authentication & Authorization
Demonstrates comprehensive auth system with JWT, OAuth2, and RBAC.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, OAuth2PasswordBearer
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import jwt
import passlib.context
from passlib.hash import bcrypt
import uuid

app = FastAPI(
    title="Advanced Authentication & Authorization",
    description="Comprehensive auth system with JWT, OAuth2, and RBAC",
    version="1.0.0"
)

# Enums
class UserRole(str, Enum):
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"
    GUEST = "guest"

class Permission(str, Enum):
    READ_USERS = "read_users"
    WRITE_USERS = "write_users"
    DELETE_USERS = "delete_users"
    READ_POSTS = "read_posts"
    WRITE_POSTS = "write_posts"
    DELETE_POSTS = "delete_posts"
    ADMIN_PANEL = "admin_panel"

class TokenType(str, Enum):
    ACCESS = "access"
    REFRESH = "refresh"

# Models
class User(BaseModel):
    id: str
    username: str
    email: EmailStr
    role: UserRole
    permissions: List[Permission]
    created_at: datetime
    last_login: Optional[datetime] = None
    is_active: bool = True

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    role: UserRole = UserRole.USER

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    scope: str = "read write"

class TokenData(BaseModel):
    user_id: str
    username: str
    role: UserRole
    permissions: List[Permission]
    token_type: TokenType
    exp: datetime

class Role(BaseModel):
    name: UserRole
    permissions: List[Permission]
    description: str

# JWT Configuration
JWT_SECRET = "your-secret-key-here"
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Password hashing
pwd_context = passlib.context.CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security schemes
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")
bearer_scheme = HTTPBearer()

# Role-Based Access Control (RBAC)
class RBACManager:
    def __init__(self):
        self.role_permissions = {
            UserRole.GUEST: [Permission.READ_POSTS],
            UserRole.USER: [Permission.READ_POSTS, Permission.WRITE_POSTS],
            UserRole.MODERATOR: [
                Permission.READ_POSTS, Permission.WRITE_POSTS, Permission.DELETE_POSTS,
                Permission.READ_USERS
            ],
            UserRole.ADMIN: list(Permission)  # All permissions
        }
    
    def get_role_permissions(self, role: UserRole) -> List[Permission]:
        """Get permissions for a role"""
        return self.role_permissions.get(role, [])
    
    def has_permission(self, user_role: UserRole, permission: Permission) -> bool:
        """Check if role has permission"""
        return permission in self.get_role_permissions(user_role)
    
    def assign_role(self, user_id: str, role: UserRole):
        """Assign role to user (in real implementation, update database)"""
        pass

# User Store (Mock Database)
class UserStore:
    def __init__(self, rbac_manager: RBACManager):
        self.users = {}
        self.rbac_manager = rbac_manager
        self.next_id = 1
    
    def create_user(self, user_data: UserCreate) -> User:
        """Create new user"""
        # Check if username or email already exists
        for user in self.users.values():
            if user.username == user_data.username:
                raise HTTPException(status_code=400, detail="Username already exists")
            if user.email == user_data.email:
                raise HTTPException(status_code=400, detail="Email already exists")
        
        user_id = f"user_{self.next_id:06d}"
        self.next_id += 1
        
        # Hash password
        password_hash = pwd_context.hash(user_data.password)
        
        # Get permissions for role
        permissions = self.rbac_manager.get_role_permissions(user_data.role)
        
        user = User(
            id=user_id,
            username=user_data.username,
            email=user_data.email,
            role=user_data.role,
            permissions=permissions,
            created_at=datetime.now(),
            is_active=True
        )
        
        # Store user with hashed password
        self.users[user_id] = {
            "user": user,
            "password_hash": password_hash
        }
        
        return user
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user with username and password"""
        for user_data in self.users.values():
            user = user_data["user"]
            if user.username == username and user.is_active:
                if pwd_context.verify(password, user_data["password_hash"]):
                    # Update last login
                    user.last_login = datetime.now()
                    return user
        return None
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        user_data = self.users.get(user_id)
        return user_data["user"] if user_data else None
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        for user_data in self.users.values():
            if user_data["user"].username == username:
                return user_data["user"]
        return None
    
    def update_user_role(self, user_id: str, new_role: UserRole) -> bool:
        """Update user role"""
        if user_id not in self.users:
            return False
        
        user = self.users[user_id]["user"]
        user.role = new_role
        user.permissions = self.rbac_manager.get_role_permissions(new_role)
        return True
    
    def list_users(self) -> List[User]:
        """List all users"""
        return [user_data["user"] for user_data in self.users.values()]

# JWT Token Manager
class TokenManager:
    def __init__(self, secret_key: str, algorithm: str):
        self.secret_key = secret_key
        self.algorithm = algorithm
    
    def create_access_token(self, user: User) -> str:
        """Create JWT access token"""
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        payload = {
            "user_id": user.id,
            "username": user.username,
            "role": user.role.value,
            "permissions": [p.value for p in user.permissions],
            "token_type": TokenType.ACCESS.value,
            "exp": expire,
            "iat": datetime.utcnow()
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def create_refresh_token(self, user: User) -> str:
        """Create JWT refresh token"""
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        
        payload = {
            "user_id": user.id,
            "username": user.username,
            "token_type": TokenType.REFRESH.value,
            "exp": expire,
            "iat": datetime.utcnow()
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_token(self, token: str, token_type: TokenType = TokenType.ACCESS) -> Optional[TokenData]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # Check token type
            if payload.get("token_type") != token_type.value:
                return None
            
            # Convert permissions back to enum
            permissions = [Permission(p) for p in payload.get("permissions", [])]
            
            return TokenData(
                user_id=payload["user_id"],
                username=payload["username"],
                role=UserRole(payload["role"]),
                permissions=permissions,
                token_type=TokenType(payload["token_type"]),
                exp=datetime.fromtimestamp(payload["exp"])
            )
        
        except jwt.ExpiredSignatureError:
            return None
        except jwt.JWTError:
            return None

# Initialize components
rbac_manager = RBACManager()
user_store = UserStore(rbac_manager)
token_manager = TokenManager(JWT_SECRET, JWT_ALGORITHM)

# Authentication dependencies
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> User:
    """Get current user from JWT token"""
    token = credentials.credentials
    token_data = token_manager.verify_token(token, TokenType.ACCESS)
    
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = user_store.get_user(token_data.user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user"""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# Authorization dependencies
def require_permission(permission: Permission):
    """Dependency to require specific permission"""
    def permission_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if not rbac_manager.has_permission(current_user.role, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission.value}' required"
            )
        return current_user
    return permission_checker

def require_role(role: UserRole):
    """Dependency to require specific role"""
    def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.role != role and current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{role.value}' required"
            )
        return current_user
    return role_checker

# API Endpoints

# Authentication endpoints
@app.post("/auth/register", response_model=User)
async def register(user_data: UserCreate):
    """Register new user"""
    user = user_store.create_user(user_data)
    return user

@app.post("/auth/login", response_model=Token)
async def login(login_data: UserLogin):
    """Login user and return tokens"""
    user = user_store.authenticate_user(login_data.username, login_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = token_manager.create_access_token(user)
    refresh_token = token_manager.create_refresh_token(user)
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@app.post("/auth/refresh", response_model=Token)
async def refresh_token(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    """Refresh access token using refresh token"""
    token = credentials.credentials
    token_data = token_manager.verify_token(token, TokenType.REFRESH)
    
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user = user_store.get_user(token_data.user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    access_token = token_manager.create_access_token(user)
    refresh_token = token_manager.create_refresh_token(user)
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

# User management endpoints
@app.get("/users/me", response_model=User)
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """Get current user information"""
    return current_user

@app.get("/users", response_model=List[User])
async def list_users(current_user: User = Depends(require_permission(Permission.READ_USERS))):
    """List all users (requires read_users permission)"""
    return user_store.list_users()

@app.patch("/users/{user_id}/role")
async def update_user_role(
    user_id: str,
    new_role: UserRole,
    current_user: User = Depends(require_permission(Permission.WRITE_USERS))
):
    """Update user role (requires write_users permission)"""
    success = user_store.update_user_role(user_id, new_role)
    
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": f"User {user_id} role updated to {new_role.value}"}

# Permission and role management
@app.get("/roles", response_model=List[Role])
async def list_roles(current_user: User = Depends(get_current_active_user)):
    """List all available roles and their permissions"""
    roles = []
    for role_enum in UserRole:
        permissions = rbac_manager.get_role_permissions(role_enum)
        roles.append(Role(
            name=role_enum,
            permissions=permissions,
            description=f"{role_enum.value} role with {len(permissions)} permissions"
        ))
    return roles

@app.get("/permissions")
async def list_permissions(current_user: User = Depends(get_current_active_user)):
    """List all available permissions"""
    return {"permissions": [{"name": p.value} for p in Permission]}

# Protected endpoints with different permission requirements
@app.get("/admin/dashboard")
async def admin_dashboard(current_user: User = Depends(require_permission(Permission.ADMIN_PANEL))):
    """Admin dashboard (requires admin_panel permission)"""
    return {
        "message": "Welcome to admin dashboard",
        "user": current_user.username,
        "role": current_user.role.value,
        "stats": {
            "total_users": len(user_store.users),
            "active_users": len([u for u in user_store.list_users() if u.is_active])
        }
    }

@app.get("/moderator/panel")
async def moderator_panel(current_user: User = Depends(require_role(UserRole.MODERATOR))):
    """Moderator panel (requires moderator role)"""
    return {
        "message": "Welcome to moderator panel",
        "user": current_user.username,
        "role": current_user.role.value,
        "permissions": [p.value for p in current_user.permissions]
    }

# Demo endpoints
@app.post("/demo/create-users")
async def create_demo_users():
    """Create demo users with different roles"""
    
    demo_users = [
        UserCreate(username="admin", email="admin@example.com", password="admin123", role=UserRole.ADMIN),
        UserCreate(username="moderator", email="moderator@example.com", password="mod123", role=UserRole.MODERATOR),
        UserCreate(username="user1", email="user1@example.com", password="user123", role=UserRole.USER),
        UserCreate(username="user2", email="user2@example.com", password="user123", role=UserRole.USER),
        UserCreate(username="guest", email="guest@example.com", password="guest123", role=UserRole.GUEST)
    ]
    
    created_users = []
    for user_data in demo_users:
        try:
            user = user_store.create_user(user_data)
            created_users.append(user)
        except HTTPException:
            pass  # User might already exist
    
    return {
        "message": f"Created {len(created_users)} demo users",
        "users": [
            {
                "username": user.username,
                "role": user.role.value,
                "permissions": [p.value for p in user.permissions]
            }
            for user in created_users
        ],
        "login_info": {
            "admin": {"username": "admin", "password": "admin123"},
            "moderator": {"username": "moderator", "password": "mod123"},
            "user": {"username": "user1", "password": "user123"},
            "guest": {"username": "guest", "password": "guest123"}
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced Authentication & Authorization",
        "features": [
            "JWT token authentication",
            "OAuth2 password flow",
            "Role-Based Access Control (RBAC)",
            "Permission-based authorization",
            "Token refresh mechanism",
            "Password hashing with bcrypt"
        ],
        "endpoints": {
            "auth": {
                "register": "/auth/register",
                "login": "/auth/login",
                "refresh": "/auth/refresh"
            },
            "users": {
                "me": "/users/me",
                "list": "/users",
                "update_role": "/users/{user_id}/role"
            },
            "rbac": {
                "roles": "/roles",
                "permissions": "/permissions"
            },
            "protected": {
                "admin_dashboard": "/admin/dashboard",
                "moderator_panel": "/moderator/panel"
            }
        },
        "demo": "/demo/create-users",
        "roles": [role.value for role in UserRole],
        "permissions": [perm.value for perm in Permission],
        "usage": {
            "authentication": "Use OAuth2PasswordBearer with token in Authorization header",
            "authorization": "Decorate endpoints with permission or role requirements"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
