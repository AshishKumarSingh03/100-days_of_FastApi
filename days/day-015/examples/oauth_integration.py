"""
Example 3: OAuth Integration
Demonstrates OAuth provider integration and social login patterns.
"""

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from datetime import datetime
import secrets

app = FastAPI(title="OAuth Integration")

# Models
class OAuthUserInfo(BaseModel):
    provider: str
    user_id: str
    username: str
    email: str
    name: Optional[str] = None
    avatar_url: Optional[str] = None

class OAuthToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: Optional[str] = None

class OAuthCallback(BaseModel):
    code: str
    state: Optional[str] = None

# Mock OAuth providers
class OAuthProvider:
    def __init__(self, name: str, client_id: str, client_secret: str, auth_url: str, token_url: str, user_url: str):
        self.name = name
        self.client_id = client_id
        self.client_secret = client_secret
        self.auth_url = auth_url
        self.token_url = token_url
        self.user_url = user_url

# Mock provider configurations (in real app, use environment variables)
oauth_providers = {
    "github": OAuthProvider(
        name="github",
        client_id="github_client_id",
        client_secret="github_client_secret",
        auth_url="https://github.com/login/oauth/authorize",
        token_url="https://github.com/login/oauth/access_token",
        user_url="https://api.github.com/user"
    ),
    "google": OAuthProvider(
        name="google",
        client_id="google_client_id",
        client_secret="google_client_secret",
        auth_url="https://accounts.google.com/o/oauth2/v2/auth",
        token_url="https://oauth2.googleapis.com/token",
        user_url="https://www.googleapis.com/oauth2/v2/userinfo"
    )
}

# Mock databases
users_db = {}
oauth_connections_db = {}
oauth_tokens_db = {}
next_user_id = 1

# Helper functions
def generate_state() -> str:
    """Generate OAuth state parameter for CSRF protection"""
    return secrets.token_urlsafe(32)

def generate_auth_url(provider: OAuthProvider, redirect_uri: str, state: str) -> str:
    """Generate OAuth authorization URL"""
    params = {
        "client_id": provider.client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": get_provider_scope(provider.name),
        "state": state
    }
    
    param_string = "&".join([f"{k}={v}" for k, v in params.items()])
    return f"{provider.auth_url}?{param_string}"

def get_provider_scope(provider_name: str) -> str:
    """Get OAuth scope for provider"""
    scopes = {
        "github": "user:email",
        "google": "openid email profile"
    }
    return scopes.get(provider_name, "")

def exchange_code_for_token(provider: OAuthProvider, code: str) -> Dict[str, Any]:
    """Exchange authorization code for access token (mock)"""
    # In real app, make HTTP request to provider's token endpoint
    return {
        "access_token": f"mock_access_token_{secrets.token_urlsafe(16)}",
        "refresh_token": f"mock_refresh_token_{secrets.token_urlsafe(16)}",
        "expires_in": 3600,
        "token_type": "Bearer"
    }

def get_user_info(provider: OAuthProvider, access_token: str) -> OAuthUserInfo:
    """Get user info from provider (mock)"""
    # In real app, make HTTP request to provider's user info endpoint
    
    if provider.name == "github":
        return OAuthUserInfo(
            provider="github",
            user_id=f"github_user_{secrets.randbelow(10000)}",
            username=f"github_user_{secrets.randbelow(1000)}",
            email=f"user{secrets.randbelow(1000)}@github.com",
            name=f"GitHub User {secrets.randbelow(1000)}",
            avatar_url=f"https://avatars.githubusercontent.com/u/{secrets.randbelow(10000)}"
        )
    elif provider.name == "google":
        return OAuthUserInfo(
            provider="google",
            user_id=f"google_user_{secrets.randbelow(10000)}",
            username=f"user{secrets.randbelow(1000)}",
            email=f"user{secrets.randbelow(1000)}@gmail.com",
            name=f"Google User {secrets.randbelow(1000)}",
            avatar_url=f"https://lh3.googleusercontent.com/photo_{secrets.randbelow(10000)}"
        )
    
    raise HTTPException(status_code=400, detail="Unsupported provider")

def create_or_update_user(user_info: OAuthUserInfo) -> Dict[str, Any]:
    """Create or update user from OAuth info"""
    global next_user_id
    
    # Check if OAuth connection already exists
    oauth_key = f"{user_info.provider}:{user_info.user_id}"
    
    if oauth_key in oauth_connections_db:
        user_id = oauth_connections_db[oauth_key]
        user = users_db.get(user_id)
        
        if user:
            # Update user info
            user["last_login"] = datetime.now()
            user["oauth_info"] = user_info.model_dump()
            return user
    
    # Create new user
    user = {
        "id": next_user_id,
        "username": user_info.username,
        "email": user_info.email,
        "name": user_info.name,
        "avatar_url": user_info.avatar_url,
        "oauth_provider": user_info.provider,
        "oauth_user_id": user_info.user_id,
        "created_at": datetime.now(),
        "last_login": datetime.now(),
        "is_active": True
    }
    
    users_db[next_user_id] = user
    oauth_connections_db[oauth_key] = next_user_id
    next_user_id += 1
    
    return user

# OAuth Endpoints
@app.get("/auth/oauth/{provider}/login")
async def oauth_login(provider: str, request: Request):
    """Initiate OAuth login"""
    if provider not in oauth_providers:
        raise HTTPException(status_code=404, detail="OAuth provider not found")
    
    oauth_provider = oauth_providers[provider]
    
    # Generate state for CSRF protection
    state = generate_state()
    
    # Store state in session (in real app, use proper session management)
    redirect_uri = f"{request.url.scheme}://{request.url.netloc}/auth/oauth/{provider}/callback"
    
    # Generate authorization URL
    auth_url = generate_auth_url(oauth_provider, redirect_uri, state)
    
    return {
        "message": f"Redirect to {provider} OAuth",
        "auth_url": auth_url,
        "state": state,
        "provider": provider
    }

@app.post("/auth/oauth/{provider}/callback", response_model=OAuthToken)
async def oauth_callback(provider: str, callback_data: OAuthCallback):
    """OAuth callback - handle authorization code"""
    if provider not in oauth_providers:
        raise HTTPException(status_code=404, detail="OAuth provider not found")
    
    oauth_provider = oauth_providers[provider]
    
    # In real app, verify state parameter for CSRF protection
    # if callback_data.state != stored_state:
    #     raise HTTPException(status_code=400, detail="Invalid state parameter")
    
    try:
        # Exchange authorization code for access token
        token_data = exchange_code_for_token(oauth_provider, callback_data.code)
        
        # Get user info from provider
        user_info = get_user_info(oauth_provider, token_data["access_token"])
        
        # Create or update user
        user = create_or_update_user(user_info)
        
        # Store OAuth token
        oauth_tokens_db[f"{provider}:{user['id']}"] = token_data
        
        # Create JWT token for your app (in real app)
        app_token = f"jwt_token_for_user_{user['id']}"
        
        return OAuthToken(
            access_token=app_token,
            expires_in=token_data["expires_in"],
            refresh_token=token_data.get("refresh_token")
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth callback failed: {str(e)}")

@app.post("/auth/oauth/{provider}/unlink")
async def unlink_oauth_account(provider: str, user_id: int):
    """Unlink OAuth account"""
    if provider not in oauth_providers:
        raise HTTPException(status_code=404, detail="OAuth provider not found")
    
    # Find and remove OAuth connection
    connections_to_remove = []
    for oauth_key, uid in oauth_connections_db.items():
        if oauth_key.startswith(f"{provider}:") and uid == user_id:
            connections_to_remove.append(oauth_key)
    
    if not connections_to_remove:
        raise HTTPException(status_code=404, detail="OAuth connection not found")
    
    for oauth_key in connections_to_remove:
        del oauth_connections_db[oauth_key]
    
    # Remove OAuth tokens
    token_key = f"{provider}:{user_id}"
    if token_key in oauth_tokens_db:
        del oauth_tokens_db[token_key]
    
    return {"message": f"Unlinked {provider} account"}

# User Management Endpoints
@app.get("/users/me")
async def get_current_user(user_id: int):
    """Get current user profile"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user": user,
        "oauth_connections": [
            key.split(":")[0] for key in oauth_connections_db.keys()
            if oauth_connections_db[key] == user_id
        ]
    }

@app.get("/users/{user_id}/oauth-connections")
async def get_user_oauth_connections(user_id: int):
    """Get user's OAuth connections"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    connections = []
    for oauth_key in oauth_connections_db.keys():
        if oauth_connections_db[oauth_key] == user_id:
            provider = oauth_key.split(":")[0]
            connections.append({
                "provider": provider,
                "connected_at": user["created_at"],
                "last_used": user.get("last_login")
            })
    
    return {"connections": connections}

# Provider Information
@app.get("/auth/providers")
async def list_oauth_providers():
    """List available OAuth providers"""
    return {
        "providers": [
            {
                "name": provider.name,
                "client_id": provider.client_id[:10] + "...",  # Hide full client ID
                "auth_url": provider.auth_url,
                "scopes": get_provider_scope(provider.name)
            }
            for provider in oauth_providers.values()
        ]
    }

# Utility endpoints
@app.get("/auth/stats")
async def get_oauth_stats():
    """Get OAuth statistics"""
    provider_stats = {}
    for oauth_key in oauth_connections_db.keys():
        provider = oauth_key.split(":")[0]
        provider_stats[provider] = provider_stats.get(provider, 0) + 1
    
    return {
        "total_users": len(users_db),
        "oauth_connections": len(oauth_connections_db),
        "active_tokens": len(oauth_tokens_db),
        "connections_by_provider": provider_stats
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "OAuth Integration Demo",
        "features": [
            "Multiple OAuth providers (GitHub, Google)",
            "Secure OAuth flow with state parameter",
            "User creation and linking",
            "OAuth token management",
            "Account unlinking"
        ],
        "endpoints": {
            "login": "/auth/oauth/{provider}/login",
            "callback": "/auth/oauth/{provider}/callback",
            "unlink": "/auth/oauth/{provider}/unlink",
            "profile": "/users/me",
            "connections": "/users/{user_id}/oauth-connections",
            "providers": "/auth/providers",
            "stats": "/auth/stats"
        },
        "supported_providers": list(oauth_providers.keys()),
        "note": "This is a demo implementation. In production, use proper OAuth libraries and session management."
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
