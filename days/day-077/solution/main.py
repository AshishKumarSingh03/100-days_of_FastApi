"""
Day 077 Solution: Advanced API Security Patterns
Demonstrates sophisticated security patterns and threat protection.
"""

from fastapi import FastAPI, HTTPException, Depends, Security
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import hashlib
import secrets

app = FastAPI(
    title="Advanced API Security Patterns",
    description="Sophisticated security patterns and threat protection demonstration",
    version="1.0.0"
)

# Enums
class SecurityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ThreatType(str, Enum):
    SQL_INJECTION = "sql_injection"
    XSS = "xss"
    CSRF = "csrf"
    RATE_LIMITING = "rate_limiting"
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"

class EncryptionType(str, Enum):
    AES256 = "aes256"
    RSA2048 = "rsa2048"
    SHA256 = "sha256"
    BCRYPT = "bcrypt"

# Models
class SecurityPolicy(BaseModel):
    id: str
    name: str
    security_level: SecurityLevel
    threat_types: List[ThreatType]
    rules: Dict[str, Any] = {}
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class SecurityEvent(BaseModel):
    id: str
    threat_type: ThreatType
    source_ip: str
    user_id: Optional[str] = None
    endpoint: str
    details: Dict[str, Any] = {}
    severity: SecurityLevel
    timestamp: datetime = Field(default_factory=datetime.now)
    resolved: bool = False

class User(BaseModel):
    id: str
    username: str
    email: str
    password_hash: str
    roles: List[str] = []
    security_level: SecurityLevel = SecurityLevel.MEDIUM
    created_at: datetime = Field(default_factory=datetime.now)
    last_login: Optional[datetime] = None

class SecurityToken(BaseModel):
    id: str
    user_id: str
    token: str
    token_type: str
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True

# Security Manager
class SecurityManager:
    def __init__(self):
        self.policies = {}
        self.events = []
        self.users = {}
        self.tokens = {}
        self.blocked_ips = {}
        self.next_policy_id = 1
        self.next_event_id = 1
        self.next_user_id = 1
        self.next_token_id = 1
        
        # Initialize default security policies
        self._initialize_default_policies()
    
    def _initialize_default_policies(self):
        """Initialize default security policies"""
        default_policies = [
            {
                "name": "SQL Injection Protection",
                "security_level": SecurityLevel.HIGH,
                "threat_types": [ThreatType.SQL_INJECTION],
                "rules": {
                    "max_query_length": 1000,
                    "blocked_patterns": ["'", "\"", ";", "--", "/*", "*/"],
                    "parameter_validation": True
                }
            },
            {
                "name": "XSS Protection",
                "security_level": SecurityLevel.HIGH,
                "threat_types": [ThreatType.XSS],
                "rules": {
                    "blocked_tags": ["<script>", "<iframe>", "<object>", "<embed>"],
                    "sanitization": True,
                    "content_security_policy": True
                }
            },
            {
                "name": "Rate Limiting",
                "security_level": SecurityLevel.MEDIUM,
                "threat_types": [ThreatType.RATE_LIMITING],
                "rules": {
                    "requests_per_minute": 100,
                    "burst_limit": 150,
                    "block_duration_minutes": 15
                }
            },
            {
                "name": "Authentication Security",
                "security_level": SecurityLevel.CRITICAL,
                "threat_types": [ThreatType.AUTHENTICATION],
                "rules": {
                    "password_min_length": 8,
                    "password_complexity": True,
                    "max_login_attempts": 5,
                    "lockout_duration_minutes": 30,
                    "mfa_required": True
                }
            }
        ]
        
        for policy_data in default_policies:
            self.create_policy(**policy_data)
    
    def create_policy(self, name: str, security_level: SecurityLevel,
                     threat_types: List[ThreatType], rules: Dict[str, Any] = None) -> str:
        """Create security policy"""
        policy_id = f"policy_{self.next_policy_id:06d}"
        self.next_policy_id += 1
        
        policy = SecurityPolicy(
            id=policy_id,
            name=name,
            security_level=security_level,
            threat_types=threat_types,
            rules=rules or {}
        )
        
        self.policies[policy_id] = policy
        return policy_id
    
    def create_user(self, username: str, email: str, password: str,
                   roles: List[str] = None, security_level: SecurityLevel = SecurityLevel.MEDIUM) -> str:
        """Create user with secure password"""
        user_id = f"user_{self.next_user_id:06d}"
        self.next_user_id += 1
        
        password_hash = self._hash_password(password)
        
        user = User(
            id=user_id,
            username=username,
            email=email,
            password_hash=password_hash,
            roles=roles or [],
            security_level=security_level
        )
        
        self.users[user_id] = user
        return user_id
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt (simplified)"""
        import hashlib
        import secrets
        
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return f"{salt}:{password_hash}"
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        try:
            salt, hash_value = password_hash.split(":")
            computed_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            return computed_hash == hash_value
        except:
            return False
    
    def authenticate_user(self, username: str, password: str, ip_address: str) -> Optional[Dict[str, Any]]:
        """Authenticate user and check security"""
        # Check if IP is blocked
        if ip_address in self.blocked_ips:
            if datetime.now() < self.blocked_ips[ip_address]:
                return {"error": "IP address is blocked"}
            else:
                del self.blocked_ips[ip_address]
        
        # Find user
        user = None
        for u in self.users.values():
            if u.username == username or u.email == username:
                user = u
                break
        
        if not user:
            self._log_security_event(
                ThreatType.AUTHENTICATION,
                ip_address,
                None,
                "/auth/login",
                {"reason": "user_not_found", "username": username},
                SecurityLevel.MEDIUM
            )
            return {"error": "Invalid credentials"}
        
        # Verify password
        if not self.verify_password(password, user.password_hash):
            self._log_security_event(
                ThreatType.AUTHENTICATION,
                ip_address,
                user.id,
                "/auth/login",
                {"reason": "invalid_password"},
                SecurityLevel.MEDIUM
            )
            return {"error": "Invalid credentials"}
        
        # Update last login
        user.last_login = datetime.now()
        
        # Generate token
        token = self._generate_token(user.id)
        
        return {
            "user_id": user.id,
            "username": user.username,
            "roles": user.roles,
            "token": token,
            "expires_at": datetime.now() + timedelta(hours=24)
        }
    
    def _generate_token(self, user_id: str) -> str:
        """Generate secure token"""
        token_id = f"token_{self.next_token_id:06d}"
        self.next_token_id += 1
        
        token = secrets.token_urlsafe(64)
        
        security_token = SecurityToken(
            id=token_id,
            user_id=user_id,
            token=token,
            token_type="jwt",
            expires_at=datetime.now() + timedelta(hours=24)
        )
        
        self.tokens[token_id] = security_token
        return token
    
    def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Validate security token"""
        for security_token in self.tokens.values():
            if security_token.token == token and security_token.is_active:
                if datetime.now() > security_token.expires_at:
                    security_token.is_active = False
                    return None
                
                user = self.users.get(security_token.user_id)
                if user:
                    return {
                        "user_id": user.id,
                        "username": user.username,
                        "roles": user.roles,
                        "security_level": user.security_level
                    }
        
        return None
    
    def check_sql_injection(self, query: str, ip_address: str, user_id: str = None) -> bool:
        """Check for SQL injection patterns"""
        policy = self._get_policy_by_threat(ThreatType.SQL_INJECTION)
        if not policy:
            return True
        
        blocked_patterns = policy.rules.get("blocked_patterns", [])
        
        for pattern in blocked_patterns:
            if pattern in query.lower():
                self._log_security_event(
                    ThreatType.SQL_INJECTION,
                    ip_address,
                    user_id,
                    "/api/query",
                    {"pattern": pattern, "query": query},
                    SecurityLevel.HIGH
                )
                return False
        
        # Check query length
        max_length = policy.rules.get("max_query_length", 1000)
        if len(query) > max_length:
            self._log_security_event(
                ThreatType.SQL_INJECTION,
                ip_address,
                user_id,
                "/api/query",
                {"reason": "query_too_long", "length": len(query)},
                SecurityLevel.MEDIUM
            )
            return False
        
        return True
    
    def check_xss(self, content: str, ip_address: str, user_id: str = None) -> bool:
        """Check for XSS patterns"""
        policy = self._get_policy_by_threat(ThreatType.XSS)
        if not policy:
            return True
        
        blocked_tags = policy.rules.get("blocked_tags", [])
        content_lower = content.lower()
        
        for tag in blocked_tags:
            if tag in content_lower:
                self._log_security_event(
                    ThreatType.XSS,
                    ip_address,
                    user_id,
                    "/api/content",
                    {"tag": tag, "content": content},
                    SecurityLevel.HIGH
                )
                return False
        
        return True
    
    def check_rate_limit(self, ip_address: str, endpoint: str) -> bool:
        """Check rate limiting"""
        policy = self._get_policy_by_threat(ThreatType.RATE_LIMITING)
        if not policy:
            return True
        
        # Simple rate limiting implementation
        requests_per_minute = policy.rules.get("requests_per_minute", 100)
        block_duration = policy.rules.get("block_duration_minutes", 15)
        
        # Check if IP is already blocked
        if ip_address in self.blocked_ips:
            if datetime.now() < self.blocked_ips[ip_address]:
                return False
            else:
                del self.blocked_ips[ip_address]
        
        # Count recent requests from this IP
        recent_events = [
            event for event in self.events
            if event.source_ip == ip_address
            and event.endpoint == endpoint
            and event.timestamp > datetime.now() - timedelta(minutes=1)
        ]
        
        if len(recent_events) >= requests_per_minute:
            # Block IP
            self.blocked_ips[ip_address] = datetime.now() + timedelta(minutes=block_duration)
            
            self._log_security_event(
                ThreatType.RATE_LIMITING,
                ip_address,
                None,
                endpoint,
                {"requests_count": len(recent_events), "limit": requests_per_minute},
                SecurityLevel.MEDIUM
            )
            return False
        
        return True
    
    def _get_policy_by_threat(self, threat_type: ThreatType) -> Optional[SecurityPolicy]:
        """Get security policy by threat type"""
        for policy in self.policies.values():
            if threat_type in policy.threat_types and policy.is_active:
                return policy
        return None
    
    def _log_security_event(self, threat_type: ThreatType, source_ip: str,
                          user_id: str, endpoint: str, details: Dict[str, Any],
                          severity: SecurityLevel):
        """Log security event"""
        event_id = f"event_{self.next_event_id:06d}"
        self.next_event_id += 1
        
        event = SecurityEvent(
            id=event_id,
            threat_type=threat_type,
            source_ip=source_ip,
            user_id=user_id,
            endpoint=endpoint,
            details=details,
            severity=severity
        )
        
        self.events.append(event)
    
    def get_security_statistics(self) -> Dict[str, Any]:
        """Get security statistics"""
        total_events = len(self.events)
        total_users = len(self.users)
        active_tokens = len([t for t in self.tokens.values() if t.is_active])
        blocked_ips_count = len(self.blocked_ips)
        
        # Threat type distribution
        threat_counts = {}
        for event in self.events:
            threat = event.threat_type.value
            threat_counts[threat] = threat_counts.get(threat, 0) + 1
        
        # Severity distribution
        severity_counts = {}
        for event in self.events:
            severity = event.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Recent events (last 24 hours)
        recent_events = [
            event for event in self.events
            if event.timestamp > datetime.now() - timedelta(hours=24)
        ]
        
        return {
            "total_events": total_events,
            "total_users": total_users,
            "active_tokens": active_tokens,
            "blocked_ips": blocked_ips_count,
            "threat_type_distribution": threat_counts,
            "severity_distribution": severity_counts,
            "recent_events_24h": len(recent_events),
            "unresolved_events": len([e for e in self.events if not e.resolved])
        }

# Initialize security manager
security_manager = SecurityManager()

# Create sample users
security_manager.create_user("admin", "admin@example.com", "SecurePass123!", ["admin"], SecurityLevel.HIGH)
security_manager.create_user("user1", "user1@example.com", "UserPass123!", ["user"], SecurityLevel.MEDIUM)
security_manager.create_user("user2", "user2@example.com", "UserPass456!", ["user"], SecurityLevel.LOW)

# API Endpoints
@app.post("/security/policies")
async def create_policy(name: str, security_level: SecurityLevel,
                     threat_types: List[ThreatType], rules: Dict[str, Any] = None):
    """Create security policy"""
    policy_id = security_manager.create_policy(name, security_level, threat_types, rules)
    return {"policy_id": policy_id, "message": "Security policy created successfully"}

@app.get("/security/policies")
async def list_policies():
    """List all security policies"""
    return {"policies": [policy.dict() for policy in security_manager.policies.values()]}

@app.post("/auth/register")
async def register_user(username: str, email: str, password: str,
                     roles: List[str] = None, security_level: SecurityLevel = SecurityLevel.MEDIUM):
    """Register new user"""
    user_id = security_manager.create_user(username, email, password, roles, security_level)
    return {"user_id": user_id, "message": "User registered successfully"}

@app.post("/auth/login")
async def login(username: str, password: str, ip_address: str = "127.0.0.1"):
    """Authenticate user"""
    result = security_manager.authenticate_user(username, password, ip_address)
    
    if "error" in result:
        raise HTTPException(status_code=401, detail=result["error"])
    
    return result

@app.post("/security/validate-sql")
async def validate_sql_query(query: str, ip_address: str = "127.0.0.1",
                         user_id: str = None):
    """Validate SQL query for injection"""
    is_valid = security_manager.check_sql_injection(query, ip_address, user_id)
    return {"query": query, "is_safe": is_valid}

@app.post("/security/validate-content")
async def validate_content(content: str, ip_address: str = "127.0.0.1",
                       user_id: str = None):
    """Validate content for XSS"""
    is_safe = security_manager.check_xss(content, ip_address, user_id)
    return {"content": content, "is_safe": is_safe}

@app.post("/security/check-rate-limit")
async def check_rate_limit(ip_address: str = "127.0.0.1",
                        endpoint: str = "/api/test"):
    """Check rate limiting"""
    is_allowed = security_manager.check_rate_limit(ip_address, endpoint)
    return {"ip_address": ip_address, "endpoint": endpoint, "allowed": is_allowed}

@app.get("/security/statistics")
async def get_security_statistics():
    """Get security statistics"""
    return security_manager.get_security_statistics()

# Demo endpoints
@app.post("/demo/security-scan")
async def security_scan_demo():
    """Demonstrate security scanning"""
    
    test_queries = [
        {"query": "SELECT * FROM users WHERE id = 1", "description": "Normal query"},
        {"query": "SELECT * FROM users WHERE id = 1; DROP TABLE users; --", "description": "SQL injection attempt"},
        {"query": "SELECT * FROM users WHERE id = '1' OR '1'='1'", "description": "SQL injection attempt"},
        {"query": "SELECT * FROM users WHERE name LIKE '%admin%'", "description": "Normal query with LIKE"}
    ]
    
    test_content = [
        {"content": "Hello, this is normal content", "description": "Normal content"},
        {"content": "<script>alert('XSS attack')</script>", "description": "XSS attempt"},
        {"content": "<iframe src='malicious.com'></iframe>", "description": "XSS attempt"},
        {"content": "This is <b>bold</b> text", "description": "Normal HTML content"}
    ]
    
    scan_results = []
    
    # Test SQL injection
    for test in test_queries:
        is_safe = security_manager.check_sql_injection(test["query"], "192.168.1.100", "user_123")
        
        scan_results.append({
            "type": "SQL Injection",
            "test": test["description"],
            "query": test["query"],
            "is_safe": is_safe,
            "risk_level": "High" if not is_safe else "Low"
        })
    
    # Test XSS
    for test in test_content:
        is_safe = security_manager.check_xss(test["content"], "192.168.1.100", "user_123")
        
        scan_results.append({
            "type": "XSS",
            "test": test["description"],
            "content": test["content"],
            "is_safe": is_safe,
            "risk_level": "High" if not is_safe else "Low"
        })
    
    return {
        "message": "Security scan demonstration completed",
        "scan_results": scan_results,
        "total_tests": len(scan_results),
        "threats_detected": len([r for r in scan_results if not r["is_safe"]])
    }

@app.post("/demo/attack-simulation")
async def attack_simulation():
    """Simulate various attack scenarios"""
    
    attack_scenarios = [
        {
            "name": "Brute Force Attack",
            "description": "Multiple login attempts",
            "simulation": "Multiple failed login attempts from same IP"
        },
        {
            "name": "Rate Limiting Attack",
            "description": "High frequency requests",
            "simulation": "100 requests per minute from single IP"
        },
        {
            "name": "SQL Injection Attack",
            "description": "Malicious SQL queries",
            "simulation": "Various SQL injection patterns"
        },
        {
            "name": "XSS Attack",
            "description": "Cross-site scripting attempts",
            "simulation": "Script injection in user input"
        }
    ]
    
    simulation_results = []
    
    for scenario in attack_scenarios:
        # Simulate attack based on scenario
        if scenario["name"] == "Brute Force Attack":
            for i in range(6):  # Exceed max attempts
                result = security_manager.authenticate_user("admin", f"wrongpass{i}", "192.168.1.200")
                if "error" in result:
                    continue
        
        elif scenario["name"] == "Rate Limiting Attack":
            for i in range(105):  # Exceed rate limit
                security_manager.check_rate_limit("192.168.1.201", "/api/data")
        
        elif scenario["name"] == "SQL Injection Attack":
            malicious_queries = [
                "'; DROP TABLE users; --",
                "' OR '1'='1",
                "UNION SELECT * FROM passwords"
            ]
            for query in malicious_queries:
                security_manager.check_sql_injection(query, "192.168.1.202", "user_456")
        
        elif scenario["name"] == "XSS Attack":
            xss_payloads = [
                "<script>alert('xss')</script>",
                "javascript:alert('xss')",
                "<img src=x onerror=alert('xss')>"
            ]
            for payload in xss_payloads:
                security_manager.check_xss(payload, "192.168.1.203", "user_789")
        
        simulation_results.append({
            "scenario": scenario["name"],
            "description": scenario["description"],
            "simulation": scenario["simulation"],
            "status": "Completed"
        })
    
    stats = security_manager.get_security_statistics()
    
    return {
        "message": "Attack simulation completed",
        "simulation_results": simulation_results,
        "security_statistics": stats
    }

@app.post("/demo/security-dashboard")
async def security_dashboard():
    """Generate security dashboard data"""
    
    stats = security_manager.get_security_statistics()
    
    # Recent security events
    recent_events = [
        event for event in security_manager.events
        if event.timestamp > datetime.now() - timedelta(hours=24)
    ]
    
    # Top threat types
    threat_counts = {}
    for event in recent_events:
        threat = event.threat_type.value
        threat_counts[threat] = threat_counts.get(threat, 0) + 1
    
    top_threats = sorted(threat_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    
    # Active security policies
    active_policies = [
        policy for policy in security_manager.policies.values()
        if policy.is_active
    ]
    
    dashboard_data = {
        "overview": {
            "total_events": stats["total_events"],
            "recent_events_24h": stats["recent_events_24h"],
            "blocked_ips": stats["blocked_ips"],
            "active_users": stats["total_users"]
        },
        "threat_analysis": {
            "top_threats": [{"threat": threat, "count": count} for threat, count in top_threats],
            "severity_distribution": stats["severity_distribution"]
        },
        "security_policies": {
            "active_policies": len(active_policies),
            "policy_levels": [p.security_level.value for p in active_policies]
        },
        "recent_events": [
            {
                "id": event.id,
                "threat_type": event.threat_type.value,
                "severity": event.severity.value,
                "source_ip": event.source_ip,
                "timestamp": event.timestamp.isoformat()
            }
            for event in recent_events[-10:]  # Last 10 events
        ]
    }
    
    return {
        "message": "Security dashboard data generated",
        "dashboard": dashboard_data,
        "generated_at": datetime.now().isoformat()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Security Patterns",
        "security_levels": [s.value for s in SecurityLevel],
        "threat_types": [t.value for t in ThreatType],
        "encryption_types": [e.value for e in EncryptionType],
        "endpoints": {
            "policies": {
                "create": "POST /security/policies",
                "list": "GET /security/policies"
            },
            "authentication": {
                "register": "POST /auth/register",
                "login": "POST /auth/login"
            },
            "validation": {
                "validate_sql": "POST /security/validate-sql",
                "validate_content": "POST /security/validate-content",
                "check_rate_limit": "POST /security/check-rate-limit"
            },
            "statistics": "GET /security/statistics"
        },
        "demo": {
            "security_scan": "/demo/security-scan",
            "attack_simulation": "/demo/attack-simulation",
            "security_dashboard": "/demo/security-dashboard"
        },
        "features": [
            "SQL injection protection",
            "XSS prevention",
            "Rate limiting",
            "Authentication security",
            "Token-based authorization",
            "IP blocking",
            "Security event logging",
            "Threat detection"
        ],
        "security_patterns": {
            "input_validation": "Validate all user inputs",
            "output_encoding": "Encode outputs to prevent XSS",
            "authentication": "Strong user authentication",
            "authorization": "Role-based access control",
            "encryption": "Data encryption at rest and in transit"
        },
        "threat_protection": {
            "sql_injection": "Parameterized queries and input validation",
            "xss": "Content sanitization and CSP headers",
            "csrf": "CSRF tokens and same-site cookies",
            "rate_limiting": "Request throttling and IP blocking",
            "authentication": "Password policies and MFA"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
