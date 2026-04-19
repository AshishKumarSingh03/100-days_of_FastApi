"""
Example 3: Refresh Token Pattern
Demonstrates access token refresh with refresh tokens for better security.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from datetime import datetime, timedelta
import jwt

app = FastAPI(title="Refresh Token Pattern")

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15  # Short-lived access tokens
REFRESH_TOKEN_EXPIRE_DAYS = 7     # Long-lived refresh tokens

# Models
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class RefreshRequest(BaseModel):
    refresh_token: str

class User(BaseModel):
    username: str
    password: str

# Mock databases
fake_users_db = {
    "alice": {"username": "alice", "password": "fakehashedpassword"},
    "bob": {"username": "bob", "password": "fakehashedpassword"}
}

refresh_tokens_db = {}  # Store valid refresh tokens

# Token functions
def create_access_token(data: dict, expires_delta: timedelta = None):
    """Create short-lived access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({
        "exp": expire,
        "type": "access"
    })
    
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict):
    """Create long-lived refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({
        "exp": expire,
        "type": "refresh"
    })
    
    refresh_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    # Store refresh token
    refresh_tokens_db[refresh_token] = data["username"]
    
    return refresh_token

def verify_access_token(token: str):
    """Verify access token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        username = payload.get("sub")
        
        if token_type != "access" or not username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid access token"
            )
        
        return username
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token"
        )

def verify_refresh_token(token: str):
    """Verify refresh token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        username = payload.get("sub")
        
        if token_type != "refresh" or not username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Check if refresh token exists in our database
        if token not in refresh_tokens_db:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token revoked"
            )
        
        return username
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

# Authentication endpoints
@app.post("/login", response_model=Token)
async def login(user: User):
    """Login and get both access and refresh tokens"""
    user_data = fake_users_db.get(user.username)
    
    if not user_data or user_data["password"] != user.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Create access token (short-lived)
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    
    # Create refresh token (long-lived)
    refresh_token = create_refresh_token(data={"sub": user.username})
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@app.post("/refresh", response_model=Token)
async def refresh_token(refresh_request: RefreshRequest):
    """Refresh access token using refresh token"""
    username = verify_refresh_token(refresh_request.refresh_token)
    
    # Create new access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": username},
        expires_delta=access_token_expires
    )
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_request.refresh_token,  # Same refresh token
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@app.post("/logout")
async def logout(refresh_request: RefreshRequest):
    """Logout by revoking refresh token"""
    try:
        username = verify_refresh_token(refresh_request.refresh_token)
        
        # Remove refresh token from database
        if refresh_request.refresh_token in refresh_tokens_db:
            del refresh_tokens_db[refresh_request.refresh_token]
        
        return {"message": f"Successfully logged out {username}"}
    
    except HTTPException:
        # Even if token is invalid, return success for security
        return {"message": "Logout successful"}

# Protected endpoints
@app.get("/protected")
async def protected_route(authorization: str):
    """Protected route requiring valid access token"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    token = authorization.split(" ")[1]
    username = verify_access_token(token)
    
    return {
        "message": f"Hello {username}!",
        "access_granted": True,
        "timestamp": datetime.now()
    }

@app.get("/token-info")
async def get_token_info(authorization: str):
    """Get information about current token"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    token = authorization.split(" ")[1]
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"verify_exp": False})
        
        return {
            "username": payload.get("sub"),
            "token_type": payload.get("type"),
            "issued_at": datetime.fromtimestamp(payload.get("iat", 0)),
            "expires_at": datetime.fromtimestamp(payload.get("exp", 0)),
            "is_expired": datetime.utcnow() > datetime.fromtimestamp(payload.get("exp", 0))
        }
    
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

# Management endpoints
@app.get("/refresh-tokens")
async def list_refresh_tokens():
    """List all active refresh tokens (for demo)"""
    return {
        "active_refresh_tokens": len(refresh_tokens_db),
        "tokens": list(refresh_tokens_db.keys())
    }

@app.delete("/revoke-all")
async def revoke_all_tokens():
    """Revoke all refresh tokens"""
    refresh_tokens_db.clear()
    return {"message": "All refresh tokens revoked"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Refresh Token Pattern Demo",
        "features": [
            "Short-lived access tokens (15 min)",
            "Long-lived refresh tokens (7 days)",
            "Token refresh without re-login",
            "Secure logout with token revocation"
        ],
        "endpoints": {
            "login": "/login",
            "refresh": "/refresh",
            "logout": "/logout",
            "protected": "/protected",
            "token_info": "/token-info"
        },
        "usage": "1. Login to get tokens, 2. Use access token for API calls, 3. Refresh when expired"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
