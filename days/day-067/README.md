# Day 067 - Security Best Practices

🎯 **Objective**
Implement comprehensive security measures for production FastAPI applications.

📚 **Concepts Covered**
- Input validation and sanitization
- SQL injection prevention
- XSS protection
- CSRF tokens
- Security headers
- Rate limiting strategies
- Audit logging

## Implementation

**Security Headers Middleware:**
```python
@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    
    # Security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    
    return response
```

**Input Sanitization:**
```python
import bleach

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    bio: str
    
    @validator('username', 'bio')
    def sanitize_input(cls, v):
        # Remove HTML tags, escape special chars
        return bleach.clean(v, tags=[], strip=True)
    
    @validator('email')
    def validate_email(cls, v):
        return v.lower().strip()
```

**Audit Logging:**
```python
class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, ForeignKey('users.id'))
    action = Column(String)  # CREATE, UPDATE, DELETE
    resource = Column(String)  # users, orders, products
    resource_id = Column(Integer)
    old_value = Column(JSON)  # Previous state
    new_value = Column(JSON)  # New state
    ip_address = Column(String)
    user_agent = Column(String)

async def log_audit(
    session: AsyncSession,
    action: str,
    resource: str,
    resource_id: int,
    old_value: dict = None,
    new_value: dict = None,
    request: Request = None
):
    audit = AuditLog(
        action=action,
        resource=resource,
        resource_id=resource_id,
        old_value=old_value,
        new_value=new_value,
        ip_address=request.client.host if request else None,
        user_agent=request.headers.get("user-agent") if request else None
    )
    session.add(audit)
    await session.commit()
```

🔍 **Real-World Context**
Production security, compliance requirements, data protection, privacy regulations, enterprise security
