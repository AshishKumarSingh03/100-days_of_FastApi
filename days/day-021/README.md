# Day 021 - JWT Authentication Fundamentals

🎯 **Objective**
Understand JWT (JSON Web Tokens) authentication fundamentals and implement token-based auth in FastAPI.

📚 **Concepts Covered**
- What is JWT and why use it
- JWT structure (Header, Payload, Signature)
- OAuth2 Password Bearer flow
- Token encoding/decoding with PyJWT
- Security best practices

🧠 **Theory**

## JWT Structure

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.
eyJzdWIiOiIxMjM0NTY3ODkwIiwidXNlcl9pZCI6MTIzLCJleHAiOjE2MzA1MDAwMDB9.
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

**Header:** Algorithm + Token type  
**Payload:** User data + expiration  
**Signature:** Verification hash

## Why JWT?

**Stateless:** No server-side session storage  
**Secure:** Cryptographically signed  
**Portable:** Works across services  
**Standardized:** RFC 7519 specification

## OAuth2 Password Flow

FastAPI's built-in OAuth2 support:
```python
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

@app.get("/users/me")
async def read_users_me(token: str = Depends(oauth2_scheme)):
    # Token extracted from Authorization header
    payload = decode_token(token)
    return get_user(payload["user_id"])
```

🔍 **Real-World Context**

JWT is used for:
- API authentication
- Microservices communication
- Single Sign-On (SSO)
- Mobile app authentication
- Third-party integrations
