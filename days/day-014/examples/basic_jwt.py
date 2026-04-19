"""
Example 1: Basic JWT Authentication
Demonstrates fundamental JWT token creation and verification.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from datetime import datetime, timedelta
import jwt

app = FastAPI(title="Basic JWT Authentication")

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

# Models
class User(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# Mock user database
fake_users_db = {
    "alice": {
        "username": "alice",
        "password": "fakehashedpassword",
        "role": "user"
    },
    "admin": {
        "username": "admin",
        "password": "fakehashedpassword",
        "role": "admin"
    }
}

# JWT Functions
def create_access_token(data: dict, expires_delta: timedelta = None):
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        return username
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

# Authentication endpoints
@app.post("/login", response_model=Token)
async def login(user: User):
    """Login and get JWT token"""
    user_data = fake_users_db.get(user.username)
    
    if not user_data or user_data["password"] != user.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

# Protected endpoints
@app.get("/users/me")
async def read_users_me(token: str = Depends(oauth2_scheme)):
    """Get current user info"""
    username = verify_token(token)
    user_data = fake_users_db.get(username)
    
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "username": user_data["username"],
        "role": user_data["role"]
    }

@app.get("/admin/dashboard")
async def admin_dashboard(token: str = Depends(oauth2_scheme)):
    """Admin only endpoint"""
    username = verify_token(token)
    user_data = fake_users_db.get(username)
    
    if not user_data or user_data["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return {
        "message": "Welcome to admin dashboard",
        "user": username,
        "stats": {
            "total_users": len(fake_users_db),
            "system_status": "healthy"
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Basic JWT Authentication",
        "endpoints": {
            "login": "/login",
            "user_profile": "/users/me",
            "admin_dashboard": "/admin/dashboard"
        },
        "usage": "1. Login to get token, 2. Use token in Authorization header"
    }

# To run: uvicorn basic_jwt:app --reload
