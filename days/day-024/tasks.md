# Day 024 - Tasks

## Task 1: Create Refresh Token Model

Add refresh token storage:

```python
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    token_hash = Column(String, unique=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    revoked = Column(Boolean, default=False)
    
    user = relationship("User", backref="refresh_tokens")
```

---

## Task 2: Implement Token Creation

Create helper functions:

```python
def create_refresh_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, REFRESH_SECRET_KEY, algorithm=ALGORITHM)

async def store_refresh_token(user_id: int, token: str):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    db_token = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=datetime.utcnow() + timedelta(days=7)
    )
    db.add(db_token)
    await db.commit()
```

---

## Task 3: Build Refresh Endpoint

Implement token refresh:

```python
@app.post("/auth/refresh", response_model=TokenPair)
async def refresh_access_token(refresh_token: str):
    # Verify token
    try:
        payload = jwt.decode(refresh_token, REFRESH_SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "refresh":
            raise HTTPException(401, "Invalid token type")
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Refresh token expired")
    
    # Check if token exists and not revoked
    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
    db_token = await get_refresh_token_by_hash(token_hash)
    
    if not db_token or db_token.revoked:
        raise HTTPException(401, "Token revoked")
    
    # Create new tokens
    new_access = create_access_token({"user_id": payload["user_id"]})
    new_refresh = create_refresh_token({"user_id": payload["user_id"]})
    
    # Revoke old, store new
    db_token.revoked = True
    await store_refresh_token(payload["user_id"], new_refresh)
    
    return TokenPair(access_token=new_access, refresh_token=new_refresh)
```

---

## Task 4: Implement Logout

Add token revocation:

```python
@app.post("/auth/logout")
async def logout(
    refresh_token: str,
    current_user: User = Depends(get_current_user)
):
    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
    await revoke_refresh_token(token_hash)
    return {"message": "Logged out successfully"}
```

---

## Task 5: Test Token Lifecycle

Verify complete flow:

1. Login → Get token pair
2. Use access token → Works
3. Wait for access token to expire
4. Refresh → Get new pair
5. Old refresh token revoked
6. Logout → All tokens revoked

---

## 🧪 Assignment

Build **Complete Token Management System**:

**Requirements:**
- Two-token system (access + refresh)
- Refresh token rotation on use
- Token revocation on logout
- Session tracking (store IP, user agent)
- Max 5 active sessions per user
- Revoke all sessions endpoint

**Test Scenarios:**
- Access token expires → Use refresh
- Refresh token reused → Security alert
- Logout → Token invalidated
- Password change → All tokens revoked

---

## 🚀 Advanced Challenge

1. **Device Management**: View/revoke specific devices
2. **Geolocation Alerts**: Notify on new location login
3. **Automatic Expiry**: Sessions expire after inactivity
4. **Remember Me**: Extended session option (30 days)

**Next Day:** Role-Based Access Control (RBAC)
