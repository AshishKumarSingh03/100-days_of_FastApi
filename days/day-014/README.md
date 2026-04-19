# Day 014 - Authentication & JWT Tokens Basics

🎯 **Objective**
Implement secure user authentication using JWT (JSON Web Tokens) and OAuth2 password flow.

📚 **Concepts Covered**
- JWT token structure (header, payload, signature)
- OAuth2 Password Bearer flow
- Token encoding/decoding with PyJWT
- Refresh tokens pattern
- Security utilities in FastAPI
- Password hashing with bcrypt

🧠 **Theory**

## JWT Token Structure

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.
eyJzdWIiOiIxMjM0NTY3ODkwIiwidXNlcl9pZCI6MTIzfQ.
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

**Header:** Algorithm + Token type
**Payload:** User data (sub, user_id, exp)
**Signature:** Verification hash

## Password Hashing

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"])

# Hash password
hashed = pwd_context.hash("plain_password")

# Verify
is_valid = pwd_context.verify("plain_password", hashed)
```

Never store plain passwords!

## JWT Token Creation

```python
from datetime import datetime, timedelta
import jwt

def create_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    
    return jwt.encode(
        to_encode, 
        settings.SECRET_KEY, 
        algorithm="HS256"
    )
```

## OAuth2 Password Flow

```python
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

@app.get("/users/me")
async def read_users_me(token: str = Depends(oauth2_scheme)):
    # Token automatically extracted from Authorization header
    payload = verify_token(token)
    return get_user(payload["user_id"])
```

🔍 **Real-World Context**

Authentication patterns:
- **Session-based**: Traditional web apps
- **Token-based**: APIs, mobile apps, SPAs
- **OAuth providers**: Google, Facebook, GitHub login
- **2FA/MFA**: Additional security layer
