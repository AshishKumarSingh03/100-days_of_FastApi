# Day 014 - Tasks

## Task 1: Password Hashing Setup

Implement secure password storage:

1. Install `passlib[bcrypt]`
2. Create `utils/security.py`
3. Add `hash_password()` and `verify_password()`
4. Update User model to store hashed passwords

---

## Task 2: JWT Token Creation

Create authentication tokens:

1. Install `PyJWT`
2. Create `utils/jwt.py`
3. Add `create_access_token()` function
4. Set expiration time (e.g., 30 minutes)
5. Include user_id in token payload

---

## Task 3: Login Endpoint

Implement OAuth2 login:

1. Create `/auth/login` endpoint
2. Accept `username` and `password`
3. Verify credentials
4. Return JWT token
5. Use `OAuth2PasswordRequestForm`

```python
@app.post("/auth/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate(form_data.username, form_data.password)
    if not user:
        raise HTTPException(401, "Invalid credentials")
    
    token = create_access_token({"user_id": user.id})
    return {"access_token": token, "token_type": "bearer"}
```

---

## Task 4: Get Current User Dependency

Create auth dependency:

1. Add `get_current_user()` function
2. Decode and verify token
3. Fetch user from database
4. Handle expired/invalid tokens
5. Test with protected routes

---

## Task 5: Protected Endpoints

Secure your API:

1. Add `Depends(get_current_user)` to routes
2. Only authenticated users can access
3. Return current user info
4. Test unauthorized access

---

## 🧪 Assignment

Build **Complete Auth System**:

**Requirements:**
- User registration with password hashing
- Login endpoint returning JWT
- Protected endpoints requiring auth
- Token refresh mechanism
- Logout (client-side token deletion)

**Endpoints:**
- POST /auth/register
- POST /auth/login
- POST /auth/refresh
- GET /users/me (protected)

---

## 🚀 Advanced Challenge

1. **Refresh Tokens**: Long-lived refresh tokens
2. **Token Blacklisting**: Invalidate tokens before expiry
3. **Rate Limiting**: Prevent brute force attacks
4. **Remember Me**: Extended session tokens

**Next Day:** Advanced Authentication Patterns
