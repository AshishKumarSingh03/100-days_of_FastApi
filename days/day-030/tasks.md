# Day 030 - Tasks

## 🎯 Mini Project: Complete Authentication System

Build a production-ready auth system with all Phase 3 concepts.

---

## Task 1: Project Setup

Initialize the project:

1. Create directory structure (see README)
2. Set up virtual environment
3. Install dependencies:
   ```bash
   pip install "fastapi[all]" sqlalchemy[asyncio] alembic \
               asyncpg pydantic pydantic-settings \
               passlib[bcrypt] python-jose[cryptography] \
               authlib httpx slowapi email-validator
   ```
4. Create `.env` file with all required settings
5. Initialize database and Alembic

---

## Task 2: Database Models

Create all models:

**User Model:**
```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String)
    password_hash = Column(String)
    role_id = Column(Integer, ForeignKey('roles.id'))
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    role = relationship("Role", back_populates="users")
    permissions = relationship("Permission", secondary="user_permissions")
    refresh_tokens = relationship("RefreshToken", back_populates="user")
    oauth_accounts = relationship("OAuthAccount", back_populates="user")
```

**Role & Permission Models:**
```python
class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    users = relationship("User", back_populates="role")

class Permission(Base):
    __tablename__ = "permissions"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)  # e.g., "posts:create"
```

**Refresh Token Model:**
```python
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    token_hash = Column(String, unique=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="refresh_tokens")
```

6. Create migration: `alembic revision --autogenerate -m "Initial auth schema"`
7. Apply: `alembic upgrade head`
8. Seed default roles and permissions

---

## Task 3: Authentication Service

Implement core auth logic:

**Password Handling:**
```python
class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def register(self, user_data: UserCreate) -> User:
        # Validate password strength
        if not validate_password(user_data.password):
            raise HTTPException(400, "Weak password")
        
        # Check if user exists
        existing = await self.get_user_by_email(user_data.email)
        if existing:
            raise HTTPException(400, "Email already registered")
        
        # Hash password
        hashed = pwd_context.hash(user_data.password)
        
        # Create user with default role
        user = User(
            email=user_data.email,
            name=user_data.name,
            password_hash=hashed,
            role_id=await get_default_role_id()
        )
        
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        
        return user
    
    async def login(self, email: str, password: str) -> tuple[User, TokenPair]:
        user = await self.get_user_by_email(email)
        if not user or not pwd_context.verify(password, user.password_hash):
            raise HTTPException(401, "Invalid credentials")
        
        if not user.is_active:
            raise HTTPException(403, "Account deactivated")
        
        # Create tokens
        tokens = await self.create_token_pair(user)
        
        return user, tokens
```

---

## Task 4: Token Service

Implement JWT management:

```python
class TokenService:
    async def create_token_pair(self, user: User) -> TokenPair:
        access_token = self.create_access_token(user)
        refresh_token = self.create_refresh_token(user)
        
        # Store refresh token
        await self.store_refresh_token(user.id, refresh_token)
        
        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )
    
    def create_access_token(self, user: User) -> str:
        return create_access_token(
            data={
                "sub": user.email,
                "user_id": user.id,
                "role": user.role.name
            },
            expires_delta=timedelta(minutes=30)
        )
    
    def create_refresh_token(self, user: User) -> str:
        return create_refresh_token(
            data={"user_id": user.id},
            expires_delta=timedelta(days=7)
        )
    
    async def refresh_tokens(self, old_refresh_token: str) -> TokenPair:
        # Verify old token
        payload = verify_refresh_token(old_refresh_token)
        
        # Check rotation (prevent reuse)
        token_hash = hashlib.sha256(old_refresh_token.encode()).hexdigest()
        db_token = await self.get_token_by_hash(token_hash)
        
        if db_token.revoked:
            # Security breach! Revoke all user tokens
            await self.revoke_all_user_tokens(payload["user_id"])
            raise HTTPException(401, "Token reuse detected")
        
        # Create new pair
        user = await get_user(payload["user_id"])
        new_pair = await self.create_token_pair(user)
        
        # Revoke old token
        db_token.revoked = True
        
        return new_pair
```

---

## Task 5: Auth Router

Create authentication endpoints:

```python
router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate, service: AuthService = Depends()):
    user = await service.register(user_data)
    return user

@router.post("/login", response_model=TokenPair)
async def login(
    form_data: OAuth2PasswordRequestForm,
    service: AuthService = Depends()
):
    user, tokens = await service.login(form_data.username, form_data.password)
    return tokens

@router.post("/refresh", response_model=TokenPair)
async def refresh_token(
    refresh_token: str,
    service: TokenService = Depends()
):
    return await service.refresh_tokens(refresh_token)

@router.post("/logout")
async def logout(
    refresh_token: str,
    service: TokenService = Depends(),
    current_user: User = Depends(get_current_user)
):
    await service.revoke_token(refresh_token, current_user.id)
    return {"message": "Logged out"}
```

---

## Task 6: Authorization System

Implement RBAC and permissions:

```python
# Dependency for role checking
def require_role(required_roles: List[Role]):
    async def dependency(current_user: User = Depends(get_current_user)):
        if current_user.role.name not in required_roles:
            raise HTTPException(403, "Insufficient role")
        return current_user
    return dependency

# Dependency for permission checking
def require_permission(permission: Permission):
    async def dependency(current_user: User = Depends(get_current_user)):
        if permission not in current_user.permissions:
            raise HTTPException(403, f"Missing permission: {permission}")
        return current_user
    return dependency

# Usage examples
@app.delete("/users/{id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(require_role(["admin"]))
):
    pass

@app.post("/posts/")
async def create_post(
    post: PostCreate,
    user: User = Depends(require_permission("posts:create"))
):
    pass
```

---

## Task 7: OAuth Integration

Add social login:

```python
oauth_router = APIRouter(prefix="/auth/oauth", tags=["OAuth"])

@oauth_router.get("/{provider}")
async def oauth_login(provider: str, request: Request):
    if provider not in ['github', 'google']:
        raise HTTPException(400, "Unsupported provider")
    
    redirect_uri = request.url_for('oauth_callback')
    return await getattr(oauth, provider).authorize_redirect(request, redirect_uri)

@oauth_router.get("/{provider}/callback")
async def oauth_callback(provider: str, request: Request):
    token = await getattr(oauth, provider).authorize_access_token(request)
    user_info = await getattr(oauth, provider).parse_id_token(request, token)
    
    # Find or create user
    user = await get_or_create_oauth_user(provider, user_info)
    
    # Issue tokens
    tokens = await create_token_pair(user)
    
    return tokens
```

---

## Task 8: Security Middleware

Add security layers:

**Rate Limiting:**
```python
limiter = Limiter(key_func=get_client_identifier)

@app.get("/api/resource")
@limiter.limit("100/minute")  # Adjust based on user tier
async def get_resource(request: Request):
    pass
```

**Security Headers:**
```python
@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers.update({
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains"
    })
    return response
```

---

## Task 9: Testing & Documentation

Verify everything works:

1. Test registration flow
2. Test login → Get tokens
3. Test protected endpoints with access token
4. Test token refresh
5. Test logout → Token revoked
6. Test role-based access control
7. Test rate limiting
8. Test OAuth login
9. Document all endpoints with examples

---

## 🧪 Final Requirements

**Your system must have:**

✅ **Authentication:**
- Email/password registration with validation
- Secure password hashing (bcrypt)
- Login with JWT issuance
- Refresh token rotation
- Logout with token revocation
- Password reset flow

✅ **Authorization:**
- 4 roles (Guest, User, Moderator, Admin)
- 10+ permissions across resources
- Role-permission mapping
- Dynamic permission checking

✅ **Security:**
- Rate limiting (tiered by role)
- CORS properly configured
- Security headers on all responses
- Input validation everywhere
- OWASP Top 10 protection

✅ **Social Login:**
- GitHub OAuth integration
- Google OAuth integration
- Account linking
- Multiple auth methods work

✅ **Code Quality:**
- Modular structure (services, routers, schemas)
- Proper error handling
- Type hints throughout
- Comprehensive logging

---

## 🚀 Advanced Challenges

1. **Email Verification**: Send verification emails on registration
2. **2FA/MFA**: Add TOTP-based two-factor authentication
3. **Session Management**: View active sessions, revoke specific ones
4. **Audit Logging**: Log all auth events for compliance
5. **Brute Force Protection**: Account lockout after failed attempts
6. **Password History**: Prevent reusing last N passwords
7. **Device Fingerprinting**: Track and notify on new devices

---

## Submission Checklist

- [ ] All authentication flows working
- [ ] JWT with refresh tokens implemented
- [ ] RBAC system functional
- [ ] Permission system working
- [ ] OAuth login integrated
- [ ] Rate limiting applied
- [ ] Security measures in place
- [ ] All endpoints documented
- [ ] Error handling comprehensive
- [ ] Code is clean and modular

**🎉 Phase 3 Complete!**

**Next Phase:** Phase 4 - Advanced FastAPI Features (Day 031)
