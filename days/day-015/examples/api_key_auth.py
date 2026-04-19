"""
Example 2: API Key Authentication
Demonstrates API key generation, validation, and management.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import secrets

app = FastAPI(title="API Key Authentication")

# Security scheme
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Models
class APIKeyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    expires_in_days: Optional[int] = Field(None, ge=1, le=365)

class APIKeyResponse(BaseModel):
    key: str
    name: str
    description: Optional[str]
    permissions: List[str]
    created_at: datetime
    expires_at: Optional[datetime]
    last_used: Optional[datetime]

class APIKeyInfo(BaseModel):
    name: str
    description: Optional[str]
    permissions: List[str]
    created_at: datetime
    expires_at: Optional[datetime]
    last_used: Optional[datetime]
    usage_count: int

# Mock databases
users_db = {
    1: {"id": 1, "username": "alice", "role": "admin"},
    2: {"id": 2, "username": "bob", "role": "user"},
    3: {"id": 3, "username": "charlie", "role": "premium_user"}
}

api_keys_db = {}
api_key_usage_db = {}
next_key_id = 1

# Helper functions
def generate_api_key() -> str:
    """Generate secure API key"""
    return f"sk-{secrets.token_urlsafe(32)}"

def validate_api_key(api_key: str) -> Optional[Dict[str, Any]]:
    """Validate API key and return key info"""
    if not api_key:
        return None
    
    key_info = api_keys_db.get(api_key)
    if not key_info:
        return None
    
    # Check if key is expired
    if key_info.get("expires_at") and datetime.utcnow() > key_info["expires_at"]:
        return None
    
    # Update usage
    api_key_usage_db[api_key] = api_key_usage_db.get(api_key, 0) + 1
    key_info["last_used"] = datetime.utcnow()
    
    return key_info

def get_user_from_api_key(api_key_info: Dict[str, Any]) -> Dict[str, Any]:
    """Get user from API key"""
    user_id = api_key_info["user_id"]
    user = users_db.get(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

# Dependencies
async def get_api_key(api_key: str = Depends(api_key_header)) -> Dict[str, Any]:
    """Get and validate API key"""
    key_info = validate_api_key(api_key)
    
    if not key_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired API key",
            headers={"WWW-Authenticate": "ApiKey"}
        )
    
    return key_info

async def get_api_user(api_key_info: Dict[str, Any] = Depends(get_api_key)) -> Dict[str, Any]:
    """Get user from API key"""
    return get_user_from_api_key(api_key_info)

# API Key Management Endpoints
@app.post("/api-keys", response_model=APIKeyResponse)
async def create_api_key(key_data: APIKeyCreate):
    """Create new API key (mock - normally requires authentication)"""
    global next_key_id
    
    # Mock user creation (in real app, get from JWT token)
    user_id = 1  # Assume admin user
    
    # Generate API key
    api_key = generate_api_key()
    
    # Set expiration if provided
    expires_at = None
    if key_data.expires_in_days:
        expires_at = datetime.utcnow() + timedelta(days=key_data.expires_in_days)
    
    # Store API key
    key_info = {
        "id": next_key_id,
        "key": api_key,
        "name": key_data.name,
        "description": key_data.description,
        "user_id": user_id,
        "permissions": ["read", "write"],  # Mock permissions
        "created_at": datetime.utcnow(),
        "expires_at": expires_at,
        "last_used": None,
        "is_active": True
    }
    
    api_keys_db[api_key] = key_info
    api_key_usage_db[api_key] = 0
    next_key_id += 1
    
    return APIKeyResponse(
        key=key_info["key"],
        name=key_info["name"],
        description=key_info["description"],
        permissions=key_info["permissions"],
        created_at=key_info["created_at"],
        expires_at=key_info["expires_at"],
        last_used=key_info["last_used"]
    )

@app.get("/api-keys", response_model=List[APIKeyInfo])
async def list_api_keys():
    """List API keys (mock - normally requires authentication)"""
    user_id = 1  # Mock user
    
    user_keys = []
    for key_info in api_keys_db.values():
        if key_info["user_id"] == user_id and key_info["is_active"]:
            usage_count = api_key_usage_db.get(key_info["key"], 0)
            user_keys.append(APIKeyInfo(
                name=key_info["name"],
                description=key_info["description"],
                permissions=key_info["permissions"],
                created_at=key_info["created_at"],
                expires_at=key_info["expires_at"],
                last_used=key_info["last_used"],
                usage_count=usage_count
            ))
    
    return user_keys

@app.delete("/api-keys/{key_name}")
async def delete_api_key(key_name: str):
    """Delete API key"""
    user_id = 1  # Mock user
    
    # Find and delete key
    keys_to_delete = []
    for key, key_info in api_keys_db.items():
        if key_info["user_id"] == user_id and key_info["name"] == key_name:
            keys_to_delete.append(key)
    
    if not keys_to_delete:
        raise HTTPException(status_code=404, detail="API key not found")
    
    for key in keys_to_delete:
        del api_keys_db[key]
        if key in api_key_usage_db:
            del api_key_usage_db[key]
    
    return {"message": f"API key '{key_name}' deleted"}

# Protected Endpoints (API Key Auth)
@app.get("/data")
async def get_data(api_user: Dict[str, Any] = Depends(get_api_user)):
    """Get data (requires API key)"""
    return {
        "message": "Data accessed successfully",
        "user": api_user["username"],
        "role": api_user["role"],
        "timestamp": datetime.utcnow()
    }

@app.get("/profile")
async def get_profile(api_user: Dict[str, Any] = Depends(get_api_user)):
    """Get user profile (requires API key)"""
    return {
        "user": api_user,
        "message": "Profile accessed via API key"
    }

@app.post("/process")
async def process_data(
    data: Dict[str, Any],
    api_user: Dict[str, Any] = Depends(get_api_user)
):
    """Process data (requires API key)"""
    return {
        "message": "Data processed successfully",
        "processed_by": api_user["username"],
        "input_data": data,
        "timestamp": datetime.utcnow()
    }

# Admin endpoints
@app.get("/admin/api-keys")
async def admin_list_all_keys():
    """List all API keys (admin only)"""
    all_keys = []
    for key_info in api_keys_db.values():
        user = users_db.get(key_info["user_id"])
        usage_count = api_key_usage_db.get(key_info["key"], 0)
        
        all_keys.append({
            "key_id": key_info["id"],
            "name": key_info["name"],
            "user": user["username"] if user else "Unknown",
            "permissions": key_info["permissions"],
            "created_at": key_info["created_at"],
            "expires_at": key_info["expires_at"],
            "last_used": key_info["last_used"],
            "usage_count": usage_count,
            "is_active": key_info["is_active"]
        })
    
    return {"api_keys": all_keys, "total": len(all_keys)}

@app.post("/admin/revoke-key/{key_name}")
async def revoke_api_key(key_name: str):
    """Revoke API key (admin only)"""
    for key, key_info in api_keys_db.items():
        if key_info["name"] == key_name:
            key_info["is_active"] = False
            return {"message": f"API key '{key_name}' revoked"}
    
    raise HTTPException(status_code=404, detail="API key not found")

# Utility endpoints
@app.get("/api-key-stats")
async def get_api_key_stats():
    """Get API key statistics"""
    active_keys = sum(1 for k in api_keys_db.values() if k["is_active"])
    expired_keys = sum(
        1 for k in api_keys_db.values()
        if k.get("expires_at") and datetime.utcnow() > k["expires_at"]
    )
    
    total_usage = sum(api_key_usage_db.values())
    
    return {
        "total_keys": len(api_keys_db),
        "active_keys": active_keys,
        "expired_keys": expired_keys,
        "total_usage": total_usage,
        "average_usage": total_usage / max(len(api_keys_db), 1)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "API Key Authentication",
        "features": [
            "Secure API key generation",
            "Key expiration and validation",
            "Usage tracking",
            "Key management (create, list, delete, revoke)"
        ],
        "endpoints": {
            "create_key": "/api-keys",
            "list_keys": "/api-keys",
            "delete_key": "/api-keys/{key_name}",
            "protected": "/data, /profile, /process",
            "admin": "/admin/api-keys, /admin/revoke-key/{key_name}",
            "stats": "/api-key-stats"
        },
        "usage": "Add 'X-API-Key: your-key' header to authenticate"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
