"""
Day 056 Solution: Advanced API Security Patterns
Demonstrates sophisticated security patterns and threat mitigation strategies.
"""

from fastapi import FastAPI, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import hashlib
import secrets

app = FastAPI(
    title="Advanced API Security Patterns",
    description="Sophisticated security patterns and threat mitigation strategies demonstration",
    version="1.0.0"
)

# Enums
class SecurityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ThreatType(str, Enum):
    INJECTION = "injection"
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    XSS = "xss"
    CSRF = "csrf"
    RATE_LIMIT = "rate_limit"
    DATA_EXFILTRATION = "data_exfiltration"

class SecurityAction(str, Enum):
    BLOCK = "block"
    LOG = "log"
    ALERT = "alert"
    SANITIZE = "sanitize"
    QUARANTINE = "quarantine"

# Models
class SecurityPolicy(BaseModel):
    id: str
    name: str
    description: str
    threat_type: ThreatType
    security_level: SecurityLevel
    rules: List[Dict[str, Any]]
    actions: List[SecurityAction]
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class SecurityEvent(BaseModel):
    id: str
    threat_type: ThreatType
    source_ip: str
    user_agent: str
    endpoint: str
    payload: Dict[str, Any]
    risk_score: float
    actions_taken: List[SecurityAction]
    timestamp: datetime = Field(default_factory=datetime.now)
    resolved: bool = False

class SecurityRule(BaseModel):
    id: str
    name: str
    pattern: str
    threat_type: ThreatType
    action: SecurityAction
    severity: SecurityLevel
    enabled: bool = True

class UserSession(BaseModel):
    id: str
    user_id: str
    ip_address: str
    user_agent: str
    created_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    expires_at: datetime
    is_active: bool = True

# Advanced Security Manager
class AdvancedSecurityManager:
    def __init__(self):
        self.policies = {}
        self.security_events = []
        self.security_rules = {}
        self.user_sessions = {}
        self.blocked_ips = {}
        self.risk_scores = {}
        self.next_policy_id = 1
        self.next_event_id = 1
        self.next_rule_id = 1
        self.next_session_id = 1
    
    def create_security_policy(self, name: str, description: str, threat_type: ThreatType,
                           security_level: SecurityLevel, rules: List[Dict[str, Any]],
                           actions: List[SecurityAction]) -> str:
        """Create security policy"""
        policy_id = f"policy_{self.next_policy_id:06d}"
        self.next_policy_id += 1
        
        policy = SecurityPolicy(
            id=policy_id,
            name=name,
            description=description,
            threat_type=threat_type,
            security_level=security_level,
            rules=rules,
            actions=actions
        )
        
        self.policies[policy_id] = policy
        return policy_id
    
    def create_security_rule(self, name: str, pattern: str, threat_type: ThreatType,
                          action: SecurityAction, severity: SecurityLevel) -> str:
        """Create security rule"""
        rule_id = f"rule_{self.next_rule_id:06d}"
        self.next_rule_id += 1
        
        rule = SecurityRule(
            id=rule_id,
            name=name,
            pattern=pattern,
            threat_type=threat_type,
            action=action,
            severity=severity,
            enabled=True
        )
        
        self.security_rules[rule_id] = rule
        return rule_id
    
    def analyze_request(self, request: Request, payload: Dict[str, Any] = None) -> Dict[str, Any]:
        """Analyze request for security threats"""
        source_ip = self._get_client_ip(request)
        user_agent = request.headers.get("user-agent", "")
        endpoint = str(request.url.path)
        
        analysis = {
            "risk_score": 0.0,
            "threats_detected": [],
            "actions_taken": [],
            "policies_triggered": [],
            "blocked": False
        }
        
        # Check against security rules
        for rule in self.security_rules.values():
            if not rule.enabled:
                continue
            
            threat_detected = self._check_security_rule(rule, request, payload)
            if threat_detected:
                analysis["threats_detected"].append({
                    "rule_id": rule.id,
                    "threat_type": rule.threat_type,
                    "severity": rule.severity,
                    "pattern": rule.pattern,
                    "action": rule.action
                })
                
                # Update risk score
                severity_weights = {
                    SecurityLevel.LOW: 10,
                    SecurityLevel.MEDIUM: 25,
                    SecurityLevel.HIGH: 50,
                    SecurityLevel.CRITICAL: 100
                }
                analysis["risk_score"] += severity_weights.get(rule.severity, 10)
                
                # Take action
                if rule.action == SecurityAction.BLOCK:
                    analysis["blocked"] = True
                    analysis["actions_taken"].append(f"Blocked by rule: {rule.name}")
                elif rule.action == SecurityAction.ALERT:
                    analysis["actions_taken"].append(f"Alert triggered by rule: {rule.name}")
        
        # Check against policies
        for policy in self.policies.values():
            if not policy.is_active:
                continue
            
            policy_triggered = self._check_security_policy(policy, request, payload)
            if policy_triggered:
                analysis["policies_triggered"].append({
                    "policy_id": policy.id,
                    "policy_name": policy.name,
                    "threat_type": policy.threat_type,
                    "actions": policy.actions
                })
                
                # Update risk score based on policy security level
                level_weights = {
                    SecurityLevel.LOW: 5,
                    SecurityLevel.MEDIUM: 15,
                    SecurityLevel.HIGH: 30,
                    SecurityLevel.CRITICAL: 60
                }
                analysis["risk_score"] += level_weights.get(policy.security_level, 5)
        
        # Create security event if high risk
        if analysis["risk_score"] > 50:
            self._create_security_event(
                threat_type=ThreatType.INJECTION,  # Default, could be more specific
                source_ip=source_ip,
                user_agent=user_agent,
                endpoint=endpoint,
                payload=payload or {},
                risk_score=analysis["risk_score"],
                actions_taken=analysis["actions_taken"]
            )
        
        return analysis
    
    def _check_security_rule(self, rule: SecurityRule, request: Request, 
                           payload: Dict[str, Any]) -> bool:
        """Check if request matches security rule"""
        import re
        
        # Check URL patterns
        url_path = str(request.url.path)
        if re.search(rule.pattern, url_path, re.IGNORECASE):
            return True
        
        # Check payload patterns
        if payload:
            payload_str = str(payload)
            if re.search(rule.pattern, payload_str, re.IGNORECASE):
                return True
        
        # Check headers
        for header_name, header_value in request.headers.items():
            if re.search(rule.pattern, f"{header_name}:{header_value}", re.IGNORECASE):
                return True
        
        return False
    
    def _check_security_policy(self, policy: SecurityPolicy, request: Request,
                           payload: Dict[str, Any]) -> bool:
        """Check if request triggers security policy"""
        # Check policy rules
        for rule in policy.rules:
            rule_type = rule.get("type")
            
            if rule_type == "rate_limit":
                if self._check_rate_limit_rule(rule, request):
                    return True
            elif rule_type == "authentication_required":
                if self._check_auth_required_rule(rule, request):
                    return True
            elif rule_type == "ip_whitelist":
                if self._check_ip_whitelist_rule(rule, request):
                    return True
            elif rule_type == "time_based_access":
                if self._check_time_based_rule(rule, request):
                    return True
        
        return False
    
    def _check_rate_limit_rule(self, rule: Dict[str, Any], request: Request) -> bool:
        """Check rate limiting rule"""
        source_ip = self._get_client_ip(request)
        now = datetime.now()
        
        key = f"rate_limit:{source_ip}:{rule.get('window_minutes', 1)}"
        
        if key not in self.risk_scores:
            self.risk_scores[key] = []
        
        # Clean old entries
        cutoff_time = now - timedelta(minutes=rule.get('window_minutes', 1))
        self.risk_scores[key] = [
            timestamp for timestamp in self.risk_scores[key] if timestamp > cutoff_time
        ]
        
        # Add current request
        self.risk_scores[key].append(now)
        
        # Check limit
        return len(self.risk_scores[key]) > rule.get('max_requests', 100)
    
    def _check_auth_required_rule(self, rule: Dict[str, Any], request: Request) -> bool:
        """Check authentication requirement rule"""
        auth_header = request.headers.get("authorization")
        return not auth_header
    
    def _check_ip_whitelist_rule(self, rule: Dict[str, Any], request: Request) -> bool:
        """Check IP whitelist rule"""
        source_ip = self._get_client_ip(request)
        allowed_ips = rule.get("allowed_ips", [])
        return source_ip not in allowed_ips
    
    def _check_time_based_rule(self, rule: Dict[str, Any], request: Request) -> bool:
        """Check time-based access rule"""
        now = datetime.now()
        current_hour = now.hour
        
        allowed_hours = rule.get("allowed_hours", list(range(24)))
        return current_hour not in allowed_hours
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address"""
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    def _create_security_event(self, threat_type: ThreatType, source_ip: str,
                           user_agent: str, endpoint: str, payload: Dict[str, Any],
                           risk_score: float, actions_taken: List[SecurityAction]):
        """Create security event"""
        event_id = f"event_{self.next_event_id:06d}"
        self.next_event_id += 1
        
        event = SecurityEvent(
            id=event_id,
            threat_type=threat_type,
            source_ip=source_ip,
            user_agent=user_agent,
            endpoint=endpoint,
            payload=payload,
            risk_score=risk_score,
            actions_taken=actions_taken
        )
        
        self.security_events.append(event)
        
        # Auto-block if critical risk
        if risk_score > 80:
            self.block_ip(source_ip, duration_hours=24)
            event.actions_taken.append(SecurityAction.BLOCK)
        
        return event_id
    
    def block_ip(self, ip: str, duration_hours: int = 1):
        """Block IP address"""
        until_time = datetime.now() + timedelta(hours=duration_hours)
        self.blocked_ips[ip] = until_time
    
    def is_ip_blocked(self, ip: str) -> bool:
        """Check if IP is blocked"""
        if ip not in self.blocked_ips:
            return False
        
        return datetime.now() < self.blocked_ips[ip]
    
    def create_user_session(self, user_id: str, request: Request, 
                         expires_hours: int = 24) -> str:
        """Create secure user session"""
        session_id = f"session_{self.next_session_id:06d}"
        self.next_session_id += 1
        
        source_ip = self._get_client_ip(request)
        user_agent = request.headers.get("user-agent", "")
        
        session = UserSession(
            id=session_id,
            user_id=user_id,
            ip_address=source_ip,
            user_agent=user_agent,
            expires_at=datetime.now() + timedelta(hours=expires_hours)
        )
        
        self.user_sessions[session_id] = session
        return session_id
    
    def validate_session(self, session_id: str, request: Request) -> Optional[UserSession]:
        """Validate user session"""
        if session_id not in self.user_sessions:
            return None
        
        session = self.user_sessions[session_id]
        
        # Check expiration
        if datetime.now() > session.expires_at:
            session.is_active = False
            return None
        
        # Check IP binding
        current_ip = self._get_client_ip(request)
        if session.ip_address != current_ip:
            # Session hijacking attempt
            self._create_security_event(
                threat_type=ThreatType.AUTHENTICATION,
                source_ip=current_ip,
                user_agent=request.headers.get("user-agent", ""),
                endpoint="/session/validate",
                payload={"session_id": session_id},
                risk_score=75.0,
                actions_taken=[SecurityAction.ALERT, SecurityAction.BLOCK]
            )
            return None
        
        # Update last activity
        session.last_activity = datetime.now()
        return session
    
    def sanitize_input(self, data: str, threat_type: ThreatType = ThreatType.INJECTION) -> str:
        """Sanitize input based on threat type"""
        if threat_type == ThreatType.INJECTION:
            # Remove SQL injection patterns
            import re
            patterns = [
                r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)",
                r"(['\"];?\s*(OR|AND)\s+['\"]?\d+['\"]?\s*=\s*['\"]?\d+['\"]?)",
                r"(--|#|/\*|\*/)",
                r"(\b(SCRIPT|JAVASCRIPT|VBSCRIPT|ONLOAD|ONERROR)\b)",
                r"(<script[^>]*>.*?</script>)",
                r"(javascript:|vbscript:)",
                r"(<iframe[^>]*>)",
                r"(<object[^>]*>)",
                r"(<embed[^>]*>)"
            ]
            
            sanitized = data
            for pattern in patterns:
                sanitized = re.sub(pattern, "", sanitized, flags=re.IGNORECASE)
            
            return sanitized
        
        elif threat_type == ThreatType.XSS:
            # HTML encode
            import html
            return html.escape(data)
        
        elif threat_type == ThreatType.CSRF:
            # Generate CSRF token (simplified)
            return secrets.token_urlsafe(32)
        
        return data
    
    def get_security_stats(self) -> Dict[str, Any]:
        """Get security statistics"""
        now = datetime.now()
        last_24h = now - timedelta(hours=24)
        
        recent_events = [e for e in self.security_events if e.timestamp > last_24h]
        
        threat_counts = {}
        for event in recent_events:
            threat_type = event.threat_type.value
            threat_counts[threat_type] = threat_counts.get(threat_type, 0) + 1
        
        active_sessions = len([s for s in self.user_sessions.values() 
                          if s.is_active and s.expires_at > now])
        
        return {
            "total_security_events": len(self.security_events),
            "recent_events_24h": len(recent_events),
            "threat_distribution": threat_counts,
            "active_policies": len([p for p in self.policies.values() if p.is_active]),
            "active_rules": len([r for r in self.security_rules.values() if r.enabled]),
            "blocked_ips": len(self.blocked_ips),
            "active_sessions": active_sessions,
            "average_risk_score": sum(e.risk_score for e in recent_events) / len(recent_events) if recent_events else 0
        }

# Initialize security manager
security_manager = AdvancedSecurityManager()

# Create default security policies
security_manager.create_security_policy(
    "SQL Injection Protection",
    "Protect against SQL injection attacks",
    ThreatType.INJECTION,
    SecurityLevel.HIGH,
    rules=[
        {"type": "pattern", "pattern": r"(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)"}
    ],
    actions=[SecurityAction.BLOCK, SecurityAction.LOG]
)

security_manager.create_security_policy(
    "Authentication Required",
    "Require authentication for sensitive endpoints",
    ThreatType.AUTHENTICATION,
    SecurityLevel.MEDIUM,
    rules=[
        {"type": "authentication_required", "endpoints": ["/api/users", "/api/orders"]}
    ],
    actions=[SecurityAction.BLOCK, SecurityAction.ALERT]
)

security_manager.create_security_policy(
    "Rate Limiting",
    "Limit requests per IP",
    ThreatType.RATE_LIMIT,
    SecurityLevel.MEDIUM,
    rules=[
        {"type": "rate_limit", "max_requests": 100, "window_minutes": 1}
    ],
    actions=[SecurityAction.THROTTLE, SecurityAction.LOG]
)

# Create default security rules
security_manager.create_security_rule(
    "SQL Injection Detection",
    r"(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)",
    ThreatType.INJECTION,
    SecurityAction.BLOCK,
    SecurityLevel.CRITICAL
)

security_manager.create_security_rule(
    "XSS Pattern Detection",
    r"<script|javascript:|on\w+=",
    ThreatType.XSS,
    SecurityAction.SANITIZE,
    SecurityLevel.HIGH
)

security_manager.create_security_rule(
    "Path Traversal",
    r"\.\./|\.\.\\",
    ThreatType.INJECTION,
    SecurityAction.BLOCK,
    SecurityLevel.HIGH
)

# Security middleware
@app.middleware("http")
async def security_middleware(request: Request, call_next):
    """Security analysis middleware"""
    
    # Check if IP is blocked
    client_ip = security_manager._get_client_ip(request)
    if security_manager.is_ip_blocked(client_ip):
        raise HTTPException(
            status_code=403,
            detail="Access blocked due to security policy violation"
        )
    
    # Analyze request for threats
    try:
        # Get request body for analysis
        body = None
        if request.method in ["POST", "PUT", "PATCH"]:
            body = await request.json()
        
        analysis = security_manager.analyze_request(request, body)
        
        if analysis["blocked"]:
            raise HTTPException(
                status_code=403,
                detail="Request blocked by security system"
            )
        
        # Add security headers
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        
        return response
    
    except Exception as e:
        # Log security exceptions
        security_manager._create_security_event(
            threat_type=ThreatType.AUTHENTICATION,
            source_ip=client_ip,
            user_agent=request.headers.get("user-agent", ""),
            endpoint=str(request.url.path),
            payload={"error": str(e)},
            risk_score=50.0,
            actions_taken=[SecurityAction.LOG]
        )
        raise

# API Endpoints
@app.post("/security/policies")
async def create_security_policy(name: str, description: str, threat_type: ThreatType,
                             security_level: SecurityLevel, rules: List[Dict[str, Any]],
                             actions: List[SecurityAction]):
    """Create security policy"""
    policy_id = security_manager.create_security_policy(
        name, description, threat_type, security_level, rules, actions
    )
    return {"policy_id": policy_id, "message": "Security policy created"}

@app.get("/security/policies")
async def list_security_policies():
    """List all security policies"""
    return {"policies": [policy.dict() for policy in security_manager.policies.values()]}

@app.post("/security/rules")
async def create_security_rule(name: str, pattern: str, threat_type: ThreatType,
                           action: SecurityAction, severity: SecurityLevel):
    """Create security rule"""
    rule_id = security_manager.create_security_rule(name, pattern, threat_type, action, severity)
    return {"rule_id": rule_id, "message": "Security rule created"}

@app.get("/security/rules")
async def list_security_rules():
    """List all security rules"""
    return {"rules": [rule.dict() for rule in security_manager.security_rules.values()]}

@app.post("/security/sessions")
async def create_session(user_id: str, request: Request, expires_hours: int = 24):
    """Create secure user session"""
    session_id = security_manager.create_user_session(user_id, request, expires_hours)
    return {"session_id": session_id, "expires_at": security_manager.user_sessions[session_id].expires_at}

@app.get("/security/sessions/{session_id}")
async def validate_session(session_id: str, request: Request):
    """Validate user session"""
    session = security_manager.validate_session(session_id, request)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    
    return {"valid": True, "session": session.dict()}

@app.get("/security/events")
async def list_security_events(limit: int = 100):
    """List security events"""
    events = security_manager.security_events[-limit:]
    return {"events": [event.dict() for event in events]}

@app.get("/security/stats")
async def get_security_statistics():
    """Get security statistics"""
    return security_manager.get_security_stats()

@app.post("/security/sanitize")
async def sanitize_input(data: str, threat_type: ThreatType = ThreatType.INJECTION):
    """Sanitize input data"""
    sanitized = security_manager.sanitize_input(data, threat_type)
    return {
        "original": data,
        "sanitized": sanitized,
        "threat_type": threat_type.value
    }

# Demo endpoints
@app.post("/demo/test-security-rules")
async def test_security_rules():
    """Test security rules with various attack patterns"""
    
    attack_patterns = [
        {"name": "SQL Injection", "data": "SELECT * FROM users WHERE id = 1; DROP TABLE users; --"},
        {"name": "XSS Attack", "data": "<script>alert('XSS')</script>"},
        {"name": "Path Traversal", "data": "../../../etc/passwd"},
        {"name": "Command Injection", "data": "; ls -la"},
        {"name": "LDAP Injection", "data": "*)(&(objectClass=*)"}
    ]
    
    results = []
    
    for pattern in attack_patterns:
        # Simulate request analysis
        mock_request = type('MockRequest', (), {
            'url': type('MockURL', (), {'path': '/api/test'}),
            'headers': {'user-agent': 'SecurityTest/1.0'},
            'client': type('MockClient', (), {'host': '127.0.0.1'})
        })()
        
        analysis = security_manager.analyze_request(
            mock_request, 
            {"input": pattern["data"]}
        )
        
        results.append({
            "attack_name": pattern["name"],
            "input": pattern["data"],
            "risk_score": analysis["risk_score"],
            "threats_detected": analysis["threats_detected"],
            "blocked": analysis["blocked"],
            "actions_taken": analysis["actions_taken"]
        })
    
    return {
        "message": "Security rules test completed",
        "results": results,
        "summary": {
            "total_attacks": len(results),
            "blocked_attacks": len([r for r in results if r["blocked"]]),
            "high_risk_attacks": len([r for r in results if r["risk_score"] > 50])
        }
    }

@app.post("/demo/session-management")
async def demo_session_management():
    """Demonstrate secure session management"""
    
    # Simulate user login
    mock_request = type('MockRequest', (), {
        'url': type('MockURL', (), {'path': '/api/login'}),
        'headers': {'user-agent': 'Mozilla/5.0'},
        'client': type('MockClient', (), {'host': '192.168.1.100'})
    })()
    
    # Create session
    session_id = security_manager.create_user_session("user123", mock_request, expires_hours=1)
    
    # Validate session
    valid_session = security_manager.validate_session(session_id, mock_request)
    
    # Simulate session hijacking attempt
    hijack_request = type('MockRequest', (), {
        'url': type('MockURL', (), {'path': '/api/protected'}),
        'headers': {'user-agent': 'MaliciousBot/1.0'},
        'client': type('MockClient', (), {'host': '192.168.1.200'})  # Different IP
    })()
    
    hijack_result = security_manager.validate_session(session_id, hijack_request)
    
    return {
        "message": "Session management demonstration",
        "session_created": {
            "session_id": session_id,
            "user_id": "user123",
            "valid": valid_session is not None
        },
        "session_validation": {
            "same_ip": valid_session is not None,
            "different_ip": hijack_result is None
        },
        "security_events": len(security_manager.security_events)
    }

@app.post("/demo/comprehensive-security-scan")
async def comprehensive_security_scan():
    """Perform comprehensive security scan"""
    
    scan_results = {
        "vulnerability_scan": [],
        "policy_compliance": [],
        "risk_assessment": {}
    }
    
    # Simulate vulnerability scanning
    vulnerabilities = [
        {"endpoint": "/api/users", "vulnerability": "Missing authentication", "severity": "HIGH"},
        {"endpoint": "/api/search", "vulnerability": "SQL injection possible", "severity": "CRITICAL"},
        {"endpoint": "/api/upload", "vulnerability": "File upload without validation", "severity": "MEDIUM"},
        {"endpoint": "/api/profile", "vulnerability": "XSS in user data", "severity": "HIGH"}
    ]
    
    scan_results["vulnerability_scan"] = vulnerabilities
    
    # Check policy compliance
    policies = list(security_manager.policies.values())
    compliance_results = []
    
    for policy in policies:
        compliance_score = 85 + (hash(policy.id) % 15)  # Simulated compliance score
        compliance_results.append({
            "policy_name": policy.name,
            "compliance_score": compliance_score,
            "status": "COMPLIANT" if compliance_score >= 90 else "NEEDS_ATTENTION"
        })
    
    scan_results["policy_compliance"] = compliance_results
    
    # Overall risk assessment
    security_stats = security_manager.get_security_stats()
    
    scan_results["risk_assessment"] = {
        "overall_risk_level": "MEDIUM" if security_stats["average_risk_score"] < 50 else "HIGH",
        "risk_score": security_stats["average_risk_score"],
        "recommendations": [
            "Implement input validation",
            "Add rate limiting",
            "Enable authentication for all endpoints",
            "Regular security audits"
        ]
    }
    
    return {
        "message": "Comprehensive security scan completed",
        "scan_results": scan_results,
        "security_statistics": security_stats
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Security Patterns",
        "security_levels": [level.value for level in SecurityLevel],
        "threat_types": [threat.value for threat in ThreatType],
        "security_actions": [action.value for action in SecurityAction],
        "endpoints": {
            "policies": {
                "create": "POST /security/policies",
                "list": "GET /security/policies"
            },
            "rules": {
                "create": "POST /security/rules",
                "list": "GET /security/rules"
            },
            "sessions": {
                "create": "POST /security/sessions",
                "validate": "GET /security/sessions/{session_id}"
            },
            "events": {
                "list": "GET /security/events"
            },
            "stats": {
                "get": "GET /security/stats"
            },
            "tools": {
                "sanitize": "POST /security/sanitize"
            }
        },
        "demo": {
            "test_rules": "/demo/test-security-rules",
            "session_management": "/demo/session-management",
            "security_scan": "/demo/comprehensive-security-scan"
        },
        "features": [
            "Advanced threat detection",
            "Security policy management",
            "Real-time request analysis",
            "Session security",
            "IP blocking",
            "Input sanitization",
            "Security event logging",
            "Risk assessment"
        ],
        "security_concepts": {
            "defense_in_depth": "Multiple layers of security controls",
            "zero_trust": "Never trust, always verify",
            "least_privilege": "Minimum necessary access",
            "defense_in_breadth": "Multiple security approaches"
        },
        "threat_mitigation": {
            "injection_attacks": "Input validation and parameterized queries",
            "xss_attacks": "Output encoding and CSP headers",
            "csrf_attacks": "CSRF tokens and same-site cookies",
            "authentication_bypass": "Multi-factor authentication",
            "data_exfiltration": "Data loss prevention and monitoring"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
