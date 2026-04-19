# Day 021 - Tasks

## Task 1: Install JWT Dependencies

Set up required packages:

1. Install PyJWT: `pip install PyJWT`
2. Install passlib: `pip install passlib[bcrypt]`
3. Create security utilities file

---

## Task 2: Create JWT Utilities

Build token helper functions:

```python
from datetime import datetime, timedelta
import jwt

SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")
```

---

## Task 3: Implement Login Endpoint

Create OAuth2 login:

```python
from fastapi.security import OAuth2PasswordRequestForm

@app.post("/auth/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(401, "Invalid credentials")
    
    access_token = create_access_token({"sub": user.email, "user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}
```

---

## Task 4: Create Auth Dependency

Build `get_current_user()` function:

```python
async def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(401, "Invalid token")
    return await get_user_from_db(user_id)
```

---

## Task 5: Protect Endpoints

Secure your routes:

```python
@app.get("/users/me")
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

@app.get("/admin")
async def admin_route(current_user: User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(403, "Not authorized")
```

---

## 🧪 Assignment

Build **Complete JWT Auth System**:

**Requirements:**
- User registration with password hashing
- Login endpoint returning JWT
- Protected user profile endpoint
- Token includes user_id and email
- Handle expired/invalid tokens gracefully

---

## 🚀 Advanced Challenge

1. **Token Refresh**: Implement refresh token flow
2. **Token Blacklisting**: Logout before expiry
3. **Multiple Devices**: Track active sessions
4. **2FA Integration**: Add TOTP verification

**Next Day:** Login API with Access Tokens
