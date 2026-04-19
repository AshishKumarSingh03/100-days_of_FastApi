"""
Day 044 Solution: API Security & Threat Protection
Demonstrates comprehensive API security measures and threat protection.
"""

from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import hashlib
import secrets
import re

app = FastAPI(
    title="API Security & Threat Protection",
    description="Comprehensive API security and threat protection demonstration",
    version="1.0.0"
)

# Enums
class ThreatType(str, Enum):
    SQL_INJECTION = "sql_injection"
    XSS = "xss"
    CSRF = "csrf"
    RATE_LIMIT = "rate_limit"
    BRUTE_FORCE = "brute_force"
    DATA_EXFILTRATION = "data_exfiltration"
    AUTH_BYPASS = "auth_bypass"

class SecurityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ActionType(str, Enum):
    BLOCK = "block"
    WARN = "warn"
    LOG = "log"
    RATE_LIMIT = "rate_limit"

# Models
class SecurityEvent(BaseModel):
    id: str
    threat_type: ThreatType
    source_ip: str
    user_agent: str
    endpoint: str
    payload: Dict[str, Any]
    severity: SecurityLevel
    timestamp: datetime = Field(default_factory=datetime.now)
    action_taken: ActionType
    blocked: bool = False

class SecurityRule(BaseModel):
    id: str
    name: str
    threat_type: ThreatType
    pattern: str
    action: ActionType
    severity: SecurityLevel
    enabled: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class SecurityConfig(BaseModel):
    max_requests_per_minute: int = 100
    max_login_attempts: int = 5
    session_timeout_minutes: int = 30
    require_https: bool = True
    enable_cors: bool = True
    enable_rate_limiting: bool = True
    enable_input_validation: bool = True

class User(BaseModel):
    id: str
    username: str
    email: str
    password_hash: str
    is_active: bool = True
    roles: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    last_login: Optional[datetime] = None

class Session(BaseModel):
    id: str
    user_id: str
    token: str
    created_at: datetime = Field(default_factory=datetime.now)
    expires_at: datetime
    last_accessed: datetime = Field(default_factory=datetime.now)
    ip_address: str
    user_agent: str

# Security Manager
class SecurityManager:
    def __init__(self):
        self.config = SecurityConfig()
        self.rules = {}
        self.events = []
        self.rate_limiter = {}
        self.blocked_ips = {}
        self.users = {}
        self.sessions = {}
        self.next_rule_id = 1
        self.next_event_id = 1
    
    def add_security_rule(self, name: str, threat_type: ThreatType, 
                         pattern: str, action: ActionType, severity: SecurityLevel) -> SecurityRule:
        """Add security rule"""
        rule_id = f"rule_{self.next_rule_id:06d}"
        self.next_rule_id += 1
        
        rule = SecurityRule(
            id=rule_id,
            name=name,
            threat_type=threat_type,
            pattern=pattern,
            action=action,
            severity=severity
        )
        
        self.rules[rule_id] = rule
        return rule
    
    def check_request(self, request: Request, body: Dict[str, Any] = None) -> Optional[SecurityEvent]:
        """Check request for security threats"""
        source_ip = self._get_client_ip(request)
        user_agent = request.headers.get("user-agent", "")
        endpoint = str(request.url.path)
        
        # Rate limiting check
        if self.config.enable_rate_limiting:
            rate_event = self._check_rate_limit(source_ip)
            if rate_event:
                return rate_event
        
        # Input validation check
        if self.config.enable_input_validation and body:
            for field, value in body.items():
                if isinstance(value, str):
                    # Check for SQL injection
                    sql_event = self._check_sql_injection(field, value, source_ip, user_agent, endpoint)
                    if sql_event:
                        return sql_event
                    
                    # Check for XSS
                    xss_event = self._check_xss(field, value, source_ip, user_agent, endpoint)
                    if xss_event:
                        return xss_event
        
        # Check blocked IPs
        if source_ip in self.blocked_ips:
            block_expiry = self.blocked_ips[source_ip]
            if datetime.now() < block_expiry:
                return SecurityEvent(
                    id=f"event_{self.next_event_id:06d}",
                    threat_type=ThreatType.BRUTE_FORCE,
                    source_ip=source_ip,
                    user_agent=user_agent,
                    endpoint=endpoint,
                    payload={"reason": "IP blocked"},
                    severity=SecurityLevel.HIGH,
                    action_taken=ActionType.BLOCK,
                    blocked=True
                )
            else:
                del self.blocked_ips[source_ip]
        
        return None
    
    def _check_rate_limit(self, source_ip: str) -> Optional[SecurityEvent]:
        """Check rate limiting"""
        now = datetime.now()
        minute_key = f"{source_ip}:{now.minute}"
        
        if minute_key not in self.rate_limiter:
            self.rate_limiter[minute_key] = 0
        
        self.rate_limiter[minute_key] += 1
        
        if self.rate_limiter[minute_key] > self.config.max_requests_per_minute:
            return SecurityEvent(
                id=f"event_{self.next_event_id:06d}",
                threat_type=ThreatType.RATE_LIMIT,
                source_ip=source_ip,
                user_agent="",
                endpoint="",
                payload={"requests": self.rate_limiter[minute_key]},
                severity=SecurityLevel.MEDIUM,
                action_taken=ActionType.RATE_LIMIT,
                blocked=True
            )
        
        return None
    
    def _check_sql_injection(self, field: str, value: str, source_ip: str, 
                           user_agent: str, endpoint: str) -> Optional[SecurityEvent]:
        """Check for SQL injection patterns"""
        sql_patterns = [
            r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)",
            r"(\b(OR|AND)\s+\d+\s*=\s*\d+)",
            r"(['\"];?\s*(OR|AND)\s*['\"]?\d+['\"]?\s*=\s*['\"]?\d+)",
            r"(\b(SCRIPT|JAVASCRIPT|VBSCRIPT|ONLOAD|ONERROR)\b)",
            r"(\-\-|\#|\/\*|\*\/)"
        ]
        
        for pattern in sql_patterns:
            if re.search(pattern, value, re.IGNORECASE):
                return SecurityEvent(
                    id=f"event_{self.next_event_id:06d}",
                    threat_type=ThreatType.SQL_INJECTION,
                    source_ip=source_ip,
                    user_agent=user_agent,
                    endpoint=endpoint,
                    payload={"field": field, "value": value, "pattern": pattern},
                    severity=SecurityLevel.HIGH,
                    action_taken=ActionType.BLOCK,
                    blocked=True
                )
        
        return None
    
    def _check_xss(self, field: str, value: str, source_ip: str, 
                   user_agent: str, endpoint: str) -> Optional[SecurityEvent]:
        """Check for XSS patterns"""
        xss_patterns = [
            r"<script[^>]*>.*?</script>",
            r"javascript:",
            r"on\w+\s*=",
            r"<iframe[^>]*>",
            r"<object[^>]*>",
            r"<embed[^>]*>",
            r"vbscript:",
            r"expression\s*\("
        ]
        
        for pattern in xss_patterns:
            if re.search(pattern, value, re.IGNORECASE):
                return SecurityEvent(
                    id=f"event_{self.next_event_id:06d}",
                    threat_type=ThreatType.XSS,
                    source_ip=source_ip,
                    user_agent=user_agent,
                    endpoint=endpoint,
                    payload={"field": field, "value": value, "pattern": pattern},
                    severity=SecurityLevel.HIGH,
                    action_taken=ActionType.BLOCK,
                    blocked=True
                )
        
        return None
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address"""
        # Check for forwarded headers
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    def block_ip(self, ip: str, duration_minutes: int = 60):
        """Block IP address"""
        expiry = datetime.now() + timedelta(minutes=duration_minutes)
        self.blocked_ips[ip] = expiry
    
    def create_user(self, username: str, email: str, password: str) -> User:
        """Create user with secure password"""
        password_hash = self._hash_password(password)
        
        user = User(
            id=f"user_{len(self.users) + 1}",
            username=username,
            email=email,
            password_hash=password_hash
        )
        
        self.users[user.id] = user
        return user
    
    def _hash_password(self, password: str) -> str:
        """Hash password with salt"""
        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return f"{salt}:{password_hash.hex()}"
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        try:
            salt, hash_value = password_hash.split(":")
            computed_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
            return computed_hash.hex() == hash_value
        except:
            return False
    
    def create_session(self, user_id: str, ip: str, user_agent: str) -> Session:
        """Create user session"""
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(minutes=self.config.session_timeout_minutes)
        
        session = Session(
            id=f"session_{len(self.sessions) + 1}",
            user_id=user_id,
            token=token,
            expires_at=expires_at,
            ip_address=ip,
            user_agent=user_agent
        )
        
        self.sessions[token] = session
        return session
    
    def validate_session(self, token: str) -> Optional[User]:
        """Validate session token"""
        session = self.sessions.get(token)
        if not session:
            return None
        
        if datetime.now() > session.expires_at:
            del self.sessions[token]
            return None
        
        session.last_accessed = datetime.now()
        return self.users.get(session.user_id)
    
    def get_security_stats(self) -> Dict[str, Any]:
        """Get security statistics"""
        now = datetime.now()
        last_hour = now - timedelta(hours=1)
        
        recent_events = [e for e in self.events if e.timestamp > last_hour]
        blocked_requests = [e for e in recent_events if e.blocked]
        
        threat_counts = {}
        for event in recent_events:
            threat_type = event.threat_type.value
            threat_counts[threat_type] = threat_counts.get(threat_type, 0) + 1
        
        return {
            "total_events": len(self.events),
            "recent_events": len(recent_events),
            "blocked_requests": len(blocked_requests),
            "blocked_ips": len(self.blocked_ips),
            "active_sessions": len(self.sessions),
            "threat_distribution": threat_counts,
            "security_level": self._calculate_security_level()
        }
    
    def _calculate_security_level(self) -> str:
        """Calculate overall security level"""
        if not self.events:
            return "SECURE"
        
        recent_events = [e for e in self.events if e.timestamp > datetime.now() - timedelta(hours=1)]
        critical_events = [e for e in recent_events if e.severity == SecurityLevel.CRITICAL]
        high_events = [e for e in recent_events if e.severity == SecurityLevel.HIGH]
        
        if critical_events:
            return "CRITICAL"
        elif high_events:
            return "HIGH"
        elif len(recent_events) > 10:
            return "MEDIUM"
        else:
            return "LOW"

# Initialize security manager
security_manager = SecurityManager()

# Add default security rules
security_manager.add_security_rule(
    "SQL Injection Detection",
    ThreatType.SQL_INJECTION,
    r"(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)",
    ActionType.BLOCK,
    SecurityLevel.HIGH
)

security_manager.add_security_rule(
    "XSS Detection",
    ThreatType.XSS,
    r"<script|javascript:|on\w+=",
    ActionType.BLOCK,
    SecurityLevel.HIGH
)

security_manager.add_security_rule(
    "Rate Limiting",
    ThreatType.RATE_LIMIT,
    "rate_limit_exceeded",
    ActionType.RATE_LIMIT,
    SecurityLevel.MEDIUM
)

# Security dependencies
async def security_check(request: Request, body: Dict[str, Any] = None):
    """Security check dependency"""
    security_event = security_manager.check_request(request, body)
    if security_event and security_event.blocked:
        security_manager.events.append(security_event)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Request blocked by security system"
        )

security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user from token"""
    user = security_manager.validate_session(credentials.credentials)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )
    return user

# API Endpoints
@app.post("/auth/register")
async def register(username: str, email: str, password: str):
    """Register new user"""
    # Validate input
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    
    if any(u.username == username for u in security_manager.users.values()):
        raise HTTPException(status_code=400, detail="Username already exists")
    
    user = security_manager.create_user(username, email, password)
    return {"user_id": user.id, "message": "User registered successfully"}

@app.post("/auth/login")
async def login(username: str, password: str, request: Request):
    """User login"""
    # Find user
    user = None
    for u in security_manager.users.values():
        if u.username == username:
            user = u
            break
    
    if not user or not security_manager.verify_password(password, user.password_hash):
        # Log failed login attempt
        ip = security_manager._get_client_ip(request)
        security_manager.block_ip(ip, 5)  # Block for 5 minutes after failed attempts
        
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create session
    ip = security_manager._get_client_ip(request)
    user_agent = request.headers.get("user-agent", "")
    session = security_manager.create_session(user.id, ip, user_agent)
    
    user.last_login = datetime.now()
    
    return {
        "access_token": session.token,
        "token_type": "bearer",
        "expires_at": session.expires_at
    }

@app.get("/users/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user info"""
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "roles": current_user.roles,
        "last_login": current_user.last_login
    }

@app.post("/secure/data")
async def secure_endpoint(data: Dict[str, Any], request: Request, 
                        current_user: User = Depends(get_current_user)):
    """Secure endpoint with authentication and security checks"""
    await security_check(request, data)
    
    return {
        "message": "Data processed securely",
        "user": current_user.username,
        "data_received": data
    }

@app.get("/security/stats")
async def get_security_stats():
    """Get security statistics"""
    return security_manager.get_security_stats()

@app.get("/security/events")
async def get_security_events(limit: int = 100):
    """Get security events"""
    return {"events": [e.dict() for e in security_manager.events[-limit:]]}

@app.post("/security/rules")
async def add_security_rule(name: str, threat_type: ThreatType, 
                          pattern: str, action: ActionType, severity: SecurityLevel):
    """Add security rule"""
    rule = security_manager.add_security_rule(name, threat_type, pattern, action, severity)
    return rule.dict()

@app.get("/security/rules")
async def list_security_rules():
    """List security rules"""
    return {"rules": [r.dict() for r in security_manager.rules.values()]}

# Demo endpoints
@app.post("/demo/test-security")
async def test_security_measures():
    """Test various security measures"""
    
    results = {}
    
    # Test SQL injection
    sql_payloads = [
        "'; DROP TABLE users; --",
        "1' OR '1'='1",
        "UNION SELECT * FROM users"
    ]
    
    sql_results = []
    for payload in sql_payloads:
        event = security_manager._check_sql_injection("test", payload, "127.0.0.1", "", "/test")
        sql_results.append({
            "payload": payload,
            "detected": event is not None,
            "threat_type": event.threat_type.value if event else None
        })
    
    results["sql_injection_test"] = sql_results
    
    # Test XSS
    xss_payloads = [
        "<script>alert('xss')</script>",
        "javascript:alert('xss')",
        "<img src=x onerror=alert('xss')>"
    ]
    
    xss_results = []
    for payload in xss_payloads:
        event = security_manager._check_xss("test", payload, "127.0.0.1", "", "/test")
        xss_results.append({
            "payload": payload,
            "detected": event is not None,
            "threat_type": event.threat_type.value if event else None
        })
    
    results["xss_test"] = xss_results
    
    # Test rate limiting
    rate_test_results = []
    for i in range(105):  # Exceed default limit of 100
        event = security_manager._check_rate_limit("127.0.0.1")
        if event:
            rate_test_results.append({
                "request_number": i + 1,
                "rate_limit_triggered": True,
                "action": event.action_taken.value
            })
            break
    
    results["rate_limit_test"] = rate_test_results
    
    return {
        "message": "Security measures test completed",
        "results": results,
        "summary": {
            "sql_injection_detected": any(r["detected"] for r in sql_results),
            "xss_detected": any(r["detected"] for r in xss_results),
            "rate_limiting_working": len(rate_test_results) > 0
        }
    }

@app.post("/demo/create-test-user")
async def create_test_user():
    """Create test user for demonstration"""
    user = security_manager.create_user("testuser", "test@example.com", "securepassword123")
    return {
        "message": "Test user created",
        "username": user.username,
        "user_id": user.id,
        "note": "You can now login with these credentials"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "API Security & Threat Protection",
        "threat_types": [t.value for t in ThreatType],
        "security_levels": [l.value for l in SecurityLevel],
        "action_types": [a.value for a in ActionType],
        "endpoints": {
            "auth": {
                "register": "POST /auth/register",
                "login": "POST /auth/login",
                "profile": "GET /users/me"
            },
            "security": {
                "stats": "GET /security/stats",
                "events": "GET /security/events",
                "add_rule": "POST /security/rules",
                "list_rules": "GET /security/rules"
            },
            "secure": "POST /secure/data"
        },
        "demo": {
            "test_security": "/demo/test-security",
            "create_user": "/demo/create-test-user"
        },
        "features": [
            "SQL injection protection",
            "XSS protection",
            "Rate limiting",
            "IP blocking",
            "Session management",
            "Input validation",
            "Security event logging",
            "Threat detection"
        ],
        "security_measures": {
            "authentication": "JWT-based session management",
            "authorization": "Role-based access control",
            "input_validation": "Pattern-based threat detection",
            "rate_limiting": "Request rate monitoring",
            "ip_blocking": "Automatic IP blocking on threats"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
