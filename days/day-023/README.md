# Day 023 - Password Hashing & Security

🎯 **Objective**
Master password security best practices including hashing algorithms, salting, and secure storage.

📚 **Concepts Covered**
- Why hash passwords
- bcrypt algorithm fundamentals
- Salt and pepper techniques
- Password validation rules
- Secure password reset flow
- Common password attacks

🧠 **Theory**

## Password Hashing Basics

**Plain Text (NEVER DO THIS):**
```python
password = "mysecretpassword"  # ❌ Stored as-is
```

**Hashed (CORRECT):**
```python
hashed = pwd_context.hash("mysecretpassword")  # ✅ One-way function
# $2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW
```

## bcrypt Algorithm

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash password
hashed_password = pwd_context.hash(plain_password)

# Verify password
is_valid = pwd_context.verify(plain_password, hashed_password)
```

**bcrypt Features:**
- Built-in salt generation
- Configurable work factor (cost rounds)
- Slow by design (prevents brute force)
- Industry standard

## Password Requirements

Implement strong password policies:

```python
import re

def validate_password(password: str) -> bool:
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"\d", password):
        return False
    if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?]", password):
        return False
    return True
```

## Security Best Practices

1. **Minimum 12 characters**
2. **Complexity requirements** (uppercase, lowercase, numbers, symbols)
3. **Check against breached passwords** (Have I Been Pwned API)
4. **Rate limit password attempts**
5. **Never send passwords via email**
6. **Use secure password reset tokens**

🔍 **Real-World Context**

Password security in production:
- **Argon2**: Next-gen hashing algorithm (winner of Password Hashing Competition)
- **Pepper**: Server-side secret added to hashes
- **Key Derivation**: PBKDF2, scrypt for high-security applications
- **Password Managers**: Support unlimited length passwords
- **Biometric Fallback**: Face ID, fingerprint as alternative
