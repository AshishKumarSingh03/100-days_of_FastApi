"""
Example 2: Password Hashing with bcrypt
Demonstrates secure password storage and verification.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from passlib.context import CryptContext
from datetime import datetime
from typing import Dict, Optional

app = FastAPI(title="Password Hashing Demo")

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Models
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password: str = Field(..., min_length=8, max_length=100)

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    username: str
    email: str
    created_at: datetime

class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=100)

# Mock database
users_db: Dict[str, Dict] = {}

# Password functions
def hash_password(password: str) -> str:
    """Generate password hash"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_user(username: str) -> Optional[Dict]:
    """Get user by username"""
    return users_db.get(username)

# Authentication endpoints
@app.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """Register new user with hashed password"""
    # Check if user exists
    if user_data.username in users_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    # Hash password
    hashed_password = hash_password(user_data.password)
    
    # Store user
    user = {
        "username": user_data.username,
        "email": user_data.email,
        "hashed_password": hashed_password,
        "created_at": datetime.now()
    }
    
    users_db[user_data.username] = user
    
    # Return user without password
    return UserResponse(
        username=user["username"],
        email=user["email"],
        created_at=user["created_at"]
    )

@app.post("/login")
async def login(login_data: UserLogin):
    """Login with password verification"""
    user = get_user(login_data.username)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    if not verify_password(login_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    return {
        "message": "Login successful",
        "username": user["username"],
        "logged_in_at": datetime.now()
    }

@app.post("/change-password")
async def change_password(password_data: PasswordChange):
    """Change user password"""
    # This would normally require authentication
    # For demo, we'll just show the password hashing
    
    # Hash new password
    new_hashed_password = hash_password(password_data.new_password)
    
    return {
        "message": "Password hashing demonstration",
        "original_password": password_data.new_password,
        "hashed_password": new_hashed_password,
        "hash_length": len(new_hashed_password),
        "note": "In real app, you would verify current password first"
    }

@app.get("/verify-password-demo")
async def verify_password_demo():
    """Demonstrate password verification"""
    # Sample password
    password = "MySecurePassword123"
    
    # Hash it
    hashed = hash_password(password)
    
    # Verify correct password
    is_correct = verify_password(password, hashed)
    
    # Verify incorrect password
    is_incorrect = verify_password("WrongPassword", hashed)
    
    return {
        "original_password": password,
        "hashed_password": hashed,
        "verify_correct": is_correct,
        "verify_incorrect": is_incorrect,
        "hash_contains_dollar": "$" in hashed,  # bcrypt hashes contain $
        "hash_length": len(hashed)
    }

@app.get("/users")
async def list_users():
    """List all users (without passwords)"""
    safe_users = []
    for user in users_db.values():
        safe_users.append({
            "username": user["username"],
            "email": user["email"],
            "created_at": user["created_at"],
            "has_password": bool(user["hashed_password"])
        })
    
    return {"users": safe_users, "total": len(safe_users)}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Password Hashing Demo",
        "features": [
            "Secure password storage with bcrypt",
            "Password verification",
            "Password strength validation",
            "No plain text passwords stored"
        ],
        "endpoints": {
            "register": "/register",
            "login": "/login",
            "change_password": "/change-password",
            "verify_demo": "/verify-password-demo",
            "list_users": "/users"
        },
        "security_note": "Never store plain text passwords in database!"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
