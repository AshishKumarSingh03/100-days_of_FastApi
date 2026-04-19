# Day 024 - Refresh Tokens & Token Rotation

🎯 **Objective**
Implement secure token refresh mechanisms and rotation strategies for long-lived sessions.

📚 **Concepts Covered**
- Access tokens vs refresh tokens
- Token expiration strategies
- Refresh token rotation
- Token revocation
- Sliding sessions
- Security considerations

🧠 **Theory**

## Two-Token System

**Access Token:**
- Short lifespan (15-60 minutes)
- Used for API requests
- Contains user claims
- Stateless validation

**Refresh Token:**
- Long lifespan (days/weeks)
- Used only to get new access tokens
- Stored securely server-side
- Can be revoked

## Implementation Pattern

```python
class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

@app.post("/auth/login", response_model=TokenPair)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = await authenticate(form_data.username, form_data.password)
    
    # Create access token (short-lived)
    access_token = create_access_token(
        data={"user_id": user.id},
        expires_delta=timedelta(minutes=30)
    )
    
    # Create refresh token (long-lived)
    refresh_token = create_refresh_token(
        data={"user_id": user.id},
        expires_delta=timedelta(days=7)
    )
    
    # Store refresh token hash in database
    await store_refresh_token(user.id, refresh_token)
    
    return TokenPair(
        access_token=access_token,
        refresh_token=refresh_token
    )
```

## Token Rotation

```python
@app.post("/auth/refresh")
async def refresh_token(refresh_token: str):
    # Verify refresh token
    payload = verify_refresh_token(refresh_token)
    if not payload:
        raise HTTPException(401, "Invalid refresh token")
    
    # Check if token has been used (rotation violation)
    if await is_token_used(refresh_token):
        # Security breach! Revoke all tokens
        await revoke_all_user_tokens(payload["user_id"])
        raise HTTPException(401, "Token reuse detected")
    
    # Generate new token pair
    new_access = create_access_token({"user_id": payload["user_id"]})
    new_refresh = create_refresh_token({"user_id": payload["user_id"]})
    
    # Mark old token as used, store new one
    await rotate_refresh_token(refresh_token, new_refresh)
    
    return TokenPair(access_token=new_access, refresh_token=new_refresh)
```

## Security Best Practices

1. **Store refresh tokens securely** (hashed in database)
2. **Rotate on every use** (detect reuse attacks)
3. **Allow revocation** (logout, password change)
4. **Track token metadata** (IP, user agent, created_at)
5. **Limit concurrent sessions** (max N refresh tokens per user)

🔍 **Real-World Context**

Token strategies in production:
- **OAuth2 Refresh Token Grant**: Standard protocol
- **Device-specific tokens**: Different tokens per device
- **Family sharing**: Parental control over child sessions
- **Enterprise SSO**: Centralized session management
- **Compliance**: GDPR right to logout (revoke all sessions)
