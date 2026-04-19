# Day 023 - Tasks

## Task 1: Setup Password Hashing

Configure Passlib:

1. Install: `pip install passlib[bcrypt]`
2. Create `utils/security.py`
3. Configure CryptContext
4. Add hash and verify functions

---

## Task 2: Implement Password Validation

Add password strength checker:

```python
class PasswordRequirements(str, Enum):
    MIN_LENGTH = "min_length"
    UPPERCASE = "uppercase"
    LOWERCASE = "lowercase"
    DIGIT = "digit"
    SPECIAL = "special"

def validate_password_strength(password: str) -> dict:
    errors = []
    
    if len(password) < 12:
        errors.append("Password must be at least 12 characters")
    if not any(c.isupper() for c in password):
        errors.append("Password must contain uppercase letter")
    # ... more checks
    
    return {
        "valid": len(errors) == 0,
        "errors": errors
    }
```

---

## Task 3: Secure User Registration

Update registration endpoint:

```python
@app.post("/users/register")
async def register(user_data: UserCreate):
    # Validate password strength
    validation = validate_password_strength(user_data.password)
    if not validation["valid"]:
        raise HTTPException(400, validation["errors"])
    
    # Check if user exists
    existing_user = await get_user_by_email(user_data.email)
    if existing_user:
        raise HTTPException(400, "Email already registered")
    
    # Hash password
    hashed_password = pwd_context.hash(user_data.password)
    
    # Create user
    new_user = User(
        email=user_data.email,
        name=user_data.name,
        password_hash=hashed_password
    )
    
    return await create_user(new_user)
```

---

## Task 4: Password Reset Flow

Implement secure password reset:

1. **Request Reset:**
   ```python
   @app.post("/auth/password/reset/request")
   async def request_password_reset(email: str):
       user = await get_user_by_email(email)
       if user:  # Always succeed (prevent enumeration)
           token = create_reset_token(user.id)
           await send_reset_email(email, token)
       return {"message": "Reset email sent"}
   ```

2. **Confirm Reset:**
   ```python
   @app.post("/auth/password/reset/confirm")
   async def confirm_password_reset(token: str, new_password: str):
       user_id = verify_reset_token(token)
       hashed = pwd_context.hash(new_password)
       await update_user_password(user_id, hashed)
       return {"message": "Password updated"}
   ```

---

## Task 5: Test Password Security

Verify implementation:

1. Try weak passwords → Should fail
2. Try strong passwords → Should succeed
3. Verify hashes are different each time (salt)
4. Test verification works correctly
5. Check reset tokens expire

---

## 🧪 Assignment

Build **Complete Password Security System**:

**Requirements:**
- bcrypt password hashing
- Strong password validation
- Secure registration flow
- Password reset with expiring tokens
- Rate limiting on reset requests
- Password change for logged-in users

**Test Cases:**
- Weak password rejected
- Duplicate email rejected
- Reset token expires after 1 hour
- Old password required for change
- Cannot reuse last 3 passwords

---

## 🚀 Advanced Challenge

1. **Breached Password Check**: Integrate Have I Been Pwned API
2. **Password History**: Track last N passwords
3. **MFA Enrollment**: Require 2FA setup on registration
4. **Security Score**: Calculate password strength score

**Next Day:** Refresh Tokens & Token Rotation
