# Day 028 - Tasks

## Task 1: Configure CORS

Setup Cross-Origin Resource Sharing:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,  # From env
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Task 2: Add Security Headers

Implement security middleware:

```python
@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers.update({
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Referrer-Policy": "strict-origin-when-cross-origin"
    })
    return response
```

---

## Task 3: Implement Rate Limiting

Add rate limits:

```bash
pip install slowapi
```

Apply to endpoints:
- Login: 5/minute
- Registration: 10/hour
- API calls: 100/minute

---

## Task 4: Input Validation

Sanitize all inputs:

```python
class UserCreate(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100)
    
    @field_validator('email')
    def sanitize_email(cls, v):
        return v.lower().strip()
```

---

## Task 5: Security Audit Checklist

Review your API:

- [ ] All endpoints require authentication
- [ ] Proper error messages (no stack traces)
- [ ] Rate limiting enabled
- [ ] CORS configured correctly
- [ ] HTTPS enforced in production
- [ ] Sensitive data encrypted
- [ ] Logging implemented
- [ ] Dependencies up to date

---

## 🧪 Assignment

Build **Secure API Template**:

**Requirements:**
- All OWASP Top 10 mitigations
- Security headers on all responses
- Rate limiting on sensitive endpoints
- Input validation everywhere
- Comprehensive logging
- Error handling that doesn't leak info

**Test Your Security:**
- Try SQL injection → Should fail
- Try XSS → Sanitized
- Try brute force → Rate limited
- Try unauthorized access → Blocked

---

## 🚀 Advanced Challenge

1. **Security Scanner**: Integrate automated scanning
2. **Penetration Testing**: Write attack scripts
3. **Threat Modeling**: Document potential threats
4. **Compliance**: GDPR, HIPAA considerations

**Next Day:** Rate Limiting Implementation
