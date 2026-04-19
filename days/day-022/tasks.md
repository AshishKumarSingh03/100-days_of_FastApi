# Day 022 - Tasks

## Task 1: Create Authentication Router

Set up auth endpoints:

1. Create `routers/auth.py`
2. Add login endpoint
3. Use `OAuth2PasswordRequestForm`
4. Return proper token response

---

## Task 2: Implement Authentication Service

Build authentication logic:

```python
async def authenticate_user(email: str, password: str):
    user = await get_user_by_email(email)
    if not user:
        return False
    if not verify_password(password, user.password_hash):
        return False
    return user
```

---

## Task 3: Configure OAuth2 Security Scheme

Set up OAuth2 in FastAPI:

```python
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

app = FastAPI(
    title="My API",
    description="With OAuth2 authentication",
    openapi_url="/api/v1/openapi.json"
)
```

---

## Task 4: Test Login via Swagger UI

Verify OAuth2 integration:

1. Go to `/docs`
2. Click "Authorize" button
3. Enter credentials
4. Get token automatically
5. Test protected endpoints

---

## Task 5: Add Login Security

Implement security features:

1. Rate limit login attempts (e.g., 5 per minute)
2. Log failed login attempts
3. Add delay after failures
4. Return generic error messages

---

## 🧪 Assignment

Build **Production Login System**:

**Requirements:**
- OAuth2-compliant login endpoint
- Proper error responses
- Rate limiting on login
- Login attempt logging
- Token refresh capability
- Logout endpoint (token invalidation)

**Test Scenarios:**
- Valid credentials → Success
- Invalid credentials → 401
- Too many attempts → 429
- Expired account → 403

---

## 🚀 Advanced Challenge

1. **Captcha Integration**: Add after 3 failed attempts
2. **Email Verification**: Require verified email for login
3. **Session Management**: Track active sessions
4. **Geolocation**: Log IP and location of logins

**Next Day:** Password Hashing & Security
