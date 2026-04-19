"""
Day 014 Solution: Authentication & JWT Tokens Basics
Demonstrates comprehensive JWT authentication and security patterns.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from passlib.context import CryptContext
import jwt
from enum import Enum

app = FastAPI(
    title="JWT Authentication System",
    description="Comprehensive JWT authentication and authorization",
    version="1.0.0"
)

# Security Configuration
SECRET_KEY = "your-secret-key-here-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Enums
class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    MODERATOR = "moderator"

# Pydantic Models
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)

class UserResponse(UserBase):
    id: int
    role: UserRole
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[UserRole] = None

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=100)

# Mock Database
users_db = {}
refresh_tokens_db = {}
next_user_id = 1

# Security Functions
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Generate password hash"""
    return pwd_context.hash(password)

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "type": "access"
    })
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: Dict[str, Any]) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({
        "exp": expire,
        "type": "refresh"
    })
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> TokenData:
    """Verify and decode JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        role: str = payload.get("role")
        token_type: str = payload.get("type")
        
        if username is None or user_id is None:
            raise credentials_exception
        
        if token_type != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )
        
        token_data = TokenData(
            username=username,
            user_id=user_id,
            role=UserRole(role) if role else UserRole.USER
        )
        return token_data
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired"
        )
    except jwt.JWTError:
        raise credentials_exception

def verify_refresh_token(token: str) -> TokenData:
    """Verify and decode refresh token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate refresh token",
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        token_type: str = payload.get("type")
        
        if username is None or user_id is None:
            raise credentials_exception
        
        if token_type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )
        
        # Check if refresh token is still valid in database
        if token not in refresh_tokens_db:
            raise credentials_exception
        
        token_data = TokenData(username=username, user_id=user_id)
        return token_data
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired"
        )
    except jwt.JWTError:
        raise credentials_exception

# User Functions
def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    """Get user by username"""
    for user in users_db.values():
        if user["username"] == username:
            return user
    return None

def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user by ID"""
    return users_db.get(user_id)

def authenticate_user(username: str, password: str) -> Optional[Dict[str, Any]]:
    """Authenticate user with username and password"""
    user = get_user_by_username(username)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user

# Dependencies
async def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict[str, Any]:
    """Get current user from JWT token"""
    token_data = verify_token(token)
    user = get_user_by_id(token_data.user_id)
    
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user["is_active"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    return user

async def get_current_active_user(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Get current active user"""
    if not current_user["is_active"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

async def get_admin_user(current_user: Dict[str, Any] = Depends(get_current_active_user)) -> Dict[str, Any]:
    """Get admin user (role-based access)"""
    if current_user["role"] != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user

# Authentication Endpoints
@app.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """Register new user"""
    global next_user_id
    
    # Check if user already exists
    if get_user_by_username(user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email already exists
    for user in users_db.values():
        if user["email"] == user_data.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    user = {
        "id": next_user_id,
        "username": user_data.username,
        "email": user_data.email,
        "full_name": user_data.full_name,
        "hashed_password": hashed_password,
        "role": UserRole.USER,
        "is_active": True,
        "created_at": datetime.now(),
        "last_login": None
    }
    
    users_db[next_user_id] = user
    next_user_id += 1
    
    # Return user without password
    user_response = UserResponse(**user)
    return user_response

@app.post("/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login with OAuth2 password flow"""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Update last login
    user["last_login"] = datetime.now()
    
    # Create tokens
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": user["username"],
            "user_id": user["id"],
            "role": user["role"]
        },
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token(
        data={
            "sub": user["username"],
            "user_id": user["id"]
        }
    )
    
    # Store refresh token
    refresh_tokens_db[refresh_token] = user["id"]
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@app.post("/auth/refresh", response_model=Token)
async def refresh_token(refresh_request: RefreshTokenRequest):
    """Refresh access token using refresh token"""
    token_data = verify_refresh_token(refresh_request.refresh_token)
    user = get_user_by_id(token_data.user_id)
    
    if not user or not user["is_active"]:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    # Create new access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": user["username"],
            "user_id": user["id"],
            "role": user["role"]
        },
        expires_delta=access_token_expires
    )
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_request.refresh_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@app.post("/auth/logout")
async def logout(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Logout user (invalidate refresh token)"""
    # Remove all refresh tokens for this user
    tokens_to_remove = [
        token for token, user_id in refresh_tokens_db.items()
        if user_id == current_user["id"]
    ]
    
    for token in tokens_to_remove:
        del refresh_tokens_db[token]
    
    return {"message": "Successfully logged out"}

@app.post("/auth/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Change user password"""
    # Verify current password
    if not verify_password(password_data.current_password, current_user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect current password"
        )
    
    # Update password
    current_user["hashed_password"] = get_password_hash(password_data.new_password)
    
    # Invalidate all refresh tokens (force re-login)
    tokens_to_remove = [
        token for token, user_id in refresh_tokens_db.items()
        if user_id == current_user["id"]
    ]
    
    for token in tokens_to_remove:
        del refresh_tokens_db[token]
    
    return {"message": "Password changed successfully"}

# Protected Endpoints
@app.get("/users/me", response_model=UserResponse)
async def read_users_me(current_user: Dict[str, Any] = Depends(get_current_active_user)):
    """Get current user profile"""
    return UserResponse(**current_user)

@app.get("/users/profile")
async def get_user_profile(current_user: Dict[str, Any] = Depends(get_current_active_user)):
    """Get detailed user profile"""
    return {
        "user": UserResponse(**current_user),
        "permissions": {
            "can_read": True,
            "can_write": True,
            "can_delete": current_user["role"] == UserRole.ADMIN
        },
        "token_info": {
            "role": current_user["role"],
            "last_login": current_user["last_login"]
        }
    }

@app.get("/admin/users", response_model=List[UserResponse])
async def list_all_users(admin_user: Dict[str, Any] = Depends(get_admin_user)):
    """Admin only: List all users"""
    users = [UserResponse(**user) for user in users_db.values()]
    return users

@app.get("/admin/stats")
async def get_admin_stats(admin_user: Dict[str, Any] = Depends(get_admin_user)):
    """Admin only: Get system statistics"""
    active_users = sum(1 for user in users_db.values() if user["is_active"])
    total_refresh_tokens = len(refresh_tokens_db)
    
    return {
        "total_users": len(users_db),
        "active_users": active_users,
        "inactive_users": len(users_db) - active_users,
        "active_refresh_tokens": total_refresh_tokens,
        "user_roles": {
            "admin": sum(1 for user in users_db.values() if user["role"] == UserRole.ADMIN),
            "moderator": sum(1 for user in users_db.values() if user["role"] == UserRole.MODERATOR),
            "user": sum(1 for user in users_db.values() if user["role"] == UserRole.USER)
        }
    }

@app.delete("/admin/users/{user_id}")
async def delete_user(
    user_id: int,
    admin_user: Dict[str, Any] = Depends(get_admin_user)
):
    """Admin only: Delete user"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user_id == admin_user["id"]:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    
    # Delete user
    del users_db[user_id]
    
    # Remove user's refresh tokens
    tokens_to_remove = [
        token for token, uid in refresh_tokens_db.items()
        if uid == user_id
    ]
    
    for token in tokens_to_remove:
        del refresh_tokens_db[token]
    
    return {"message": f"User {user_id} deleted successfully"}

# Public Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "JWT Authentication System",
        "version": "1.0.0",
        "endpoints": {
            "auth": {
                "register": "/auth/register",
                "login": "/auth/login",
                "refresh": "/auth/refresh",
                "logout": "/auth/logout",
                "change_password": "/auth/change-password"
            },
            "protected": {
                "profile": "/users/me",
                "detailed_profile": "/users/profile"
            },
            "admin": {
                "list_users": "/admin/users",
                "stats": "/admin/stats",
                "delete_user": "/admin/users/{user_id}"
            }
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "users_count": len(users_db),
        "active_tokens": len(refresh_tokens_db)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
