# Day 022 - Login API with Access Tokens

🎯 **Objective**
Build a production-ready login API that issues secure access tokens using OAuth2 standards.

📚 **Concepts Covered**
- OAuth2PasswordRequestForm implementation
- User authentication flow
- Token endpoint security
- Response format standardization
- Error handling for authentication
- Swagger UI OAuth2 integration

🧠 **Theory**

## OAuth2 Password Flow

```
Client → POST /auth/login (username, password)
Server → Verify credentials
Server → Generate JWT token
Server → Return {access_token, token_type}
Client → Use token in Authorization header
```

## Token Endpoint Implementation

```python
from fastapi.security import OAuth2PasswordRequestForm

@app.post("/auth/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # 1. Authenticate user
    user = await authenticate(
        db=db,
        username=form_data.username,
        password=form_data.password
    )
    
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 2. Create access token
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id},
        expires_delta=access_token_expires
    )
    
    # 3. Return standardized response
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
```

## Token Response Schema

```python
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 1800  # seconds
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIs...",
                "token_type": "bearer",
                "expires_in": 1800
            }
        }
```

## Security Best Practices

1. **Rate Limiting**: Prevent brute force attacks
2. **Account Lockout**: After N failed attempts
3. **Logging**: Log all login attempts
4. **HTTPS Only**: Never send tokens over HTTP
5. **Secure Storage**: Client should store tokens securely

🔍 **Real-World Context**

Login APIs in production:
- **Multi-factor authentication**: Add TOTP/SMS verification
- **Social login**: Google, Facebook, GitHub OAuth
- **Remember me**: Extended session tokens
- **Device tracking**: Track login locations/devices
- **Audit trails**: Compliance requirements
