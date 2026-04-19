# Day 015 - Advanced Authentication Patterns

🎯 **Objective**
Master advanced authentication techniques including OAuth providers, API keys, and role-based access control.

📚 **Concepts Covered**
- OAuth with Google/GitHub
- API Key authentication
- Role-Based Access Control (RBAC)
- Permission-based authorization
- Multi-factor authentication basics
- Social login integration

🧠 **Theory**

## OAuth Provider Integration

```python
from authlib.integrations.starlette_client import OAuth

oauth = OAuth()
oauth.register(
    name='github',
    client_id=settings.GITHUB_CLIENT_ID,
    client_secret=settings.GITHUB_CLIENT_SECRET,
    access_token_url='https://github.com/login/oauth/access_token',
    authorize_url='https://github.com/login/oauth/authorize',
)
```

Redirect to provider → User authorizes → Get token → Fetch user info

## API Key Authentication

```python
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

async def get_api_key(api_key: str = Depends(api_key_header)):
    if api_key not in valid_keys:
        raise HTTPException(401, "Invalid API key")
    return api_key
```

Common for B2B APIs, service-to-service communication.

## Role-Based Access Control

```python
class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"

class User(Base):
    role = Column(String, default=Role.USER)

def require_role(required_role: Role):
    async def dependency(current_user: User = Depends(get_current_user)):
        if current_user.role != required_role:
            raise HTTPException(403, "Insufficient permissions")
        return current_user
    return dependency

@app.delete("/users/{id}", dependencies=[Depends(require_role(Role.ADMIN))])
```

🔍 **Real-World Context**

Authorization patterns:
- **RBAC**: Roles define permissions
- **ABAC**: Attributes determine access
- **ACL**: Access control lists per resource
- **Claims-based**: JWT claims define permissions
