# Day 028 - API Security Best Practices

🎯 **Objective**
Learn and implement essential API security practices to protect your FastAPI applications.

📚 **Concepts Covered**
- OWASP Top 10 for APIs
- Input validation and sanitization
- CORS configuration
- Rate limiting implementation
- Security headers
- Logging and monitoring

🧠 **Theory**

## OWASP API Security Top 10

1. **Broken Object Level Authorization** → Check ownership
2. **Broken Authentication** → Implement proper auth
3. **Excessive Data Exposure** → Return only needed data
4. **Lack of Resources & Rate Limiting** → Add limits
5. **Broken Function Level Authorization** → RBAC/permissions
6. **Mass Assignment** → Use allowlists
7. **Security Misconfiguration** → Harden settings
8. **Injection** → Validate inputs, use ORM
9. **Improper Assets Management** → Version APIs
10. **Insufficient Logging** → Log everything

## Security Headers

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Not * in production!
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response
```

## Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/api/resource")
@limiter.limit("100/minute")
async def get_resource(request: Request):
    pass
```

🔍 **Real-World Context**

Security in production:
- **WAF**: Web Application Firewall (Cloudflare, AWS WAF)
- **DDoS Protection**: Cloudflare, Akamai
- **API Gateway**: Kong, AWS API Gateway
- **Secrets Management**: HashiCorp Vault, AWS Secrets Manager
- **Security Scanning**: Snyk, Dependabot, SonarQube
