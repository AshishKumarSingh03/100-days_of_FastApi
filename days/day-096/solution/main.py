"""
Advanced Security & Compliance - Day 096
Enterprise-grade security with compliance frameworks
"""

from fastapi import FastAPI, HTTPException, Depends, Request, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from typing import Dict, Any, List, Optional
import jwt
import hashlib
import hmac
import time
import uuid
import logging
import json
import redis
from datetime import datetime, timedelta
from enum import Enum
import asyncio
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security Configuration
SECRET_KEY = "enterprise-super-secret-security-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Redis client (simulated)
class MockRedis:
    def __init__(self):
        self.data = {}
    
    async def setex(self, key: str, seconds: int, value: str):
        self.data[key] = {"value": value, "expires": time.time() + seconds}
    
    async def get(self, key: str):
        if key in self.data:
            if self.data[key]["expires"] > time.time():
                return self.data[key]["value"]
            else:
                del self.data[key]
        return None
    
    async def delete(self, key: str):
        if key in self.data:
            del self.data[key]
            return 1
        return 0
    
    async def exists(self, key: str):
        return key in self.data and self.data[key]["expires"] > time.time()

redis_client = MockRedis()

# Enums
class SecurityEventType(str, Enum):
    LOGIN_SUCCESS = "login_success"
    LOGIN_FAILED = "login_failed"
    ACCESS_DENIED = "access_denied"
    DATA_ACCESS = "data_access"
    DATA_EXPORT = "data_export"
    POLICY_VIOLATION = "policy_violation"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"

class ThreatLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ComplianceFramework(str, Enum):
    GDPR = "gdpr"
    SOC2 = "soc2"
    HIPAA = "hipaa"
    PCI_DSS = "pci_dss"

class DataSensitivity(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"

# Pydantic Models
class SecurityEventBase(BaseModel):
    event_type: SecurityEventType
    severity: ThreatLevel
    category: Optional[str] = None
    user_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    endpoint: Optional[str] = None
    method: Optional[str] = None
    request_data: Optional[Dict[str, Any]] = None

class SecurityEventCreate(SecurityEventBase):
    tenant_id: str

class SecurityEvent(SecurityEventBase):
    id: str
    tenant_id: str
    response_status: Optional[int] = None
    error_message: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    created_at: datetime
    processed: bool = False

class SecurityPolicyBase(BaseModel):
    name: str
    description: Optional[str] = None
    policy_type: str
    rules: Dict[str, Any]
    conditions: Optional[Dict[str, Any]] = None
    actions: Optional[List[str]] = None
    priority: int = 0

class SecurityPolicyCreate(SecurityPolicyBase):
    tenant_id: str

class SecurityPolicy(SecurityPolicyBase):
    id: str
    tenant_id: str
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

class DataClassificationBase(BaseModel):
    resource_type: str
    resource_id: Optional[str] = None
    field_name: Optional[str] = None
    sensitivity_level: DataSensitivity
    data_category: Optional[str] = None
    min_role_level: Optional[str] = None
    required_approvals: Optional[List[str]] = None

class DataClassificationCreate(DataClassificationBase):
    tenant_id: str
    compliance_frameworks: Optional[List[ComplianceFramework]] = None

class DataClassification(DataClassificationBase):
    id: str
    tenant_id: str
    compliance_frameworks: Optional[List[ComplianceFramework]] = []
    retention_period_days: Optional[int] = None
    legal_requirements: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

class SecurityAuditBase(BaseModel):
    audit_type: str
    scope: Optional[str] = None
    findings: Optional[Dict[str, Any]] = None
    risk_score: Optional[int] = None
    compliance_score: Optional[int] = None
    recommendations: Optional[List[str]] = None

class SecurityAuditCreate(SecurityAuditBase):
    tenant_id: str

class SecurityAudit(SecurityAuditBase):
    id: str
    tenant_id: str
    status: str = "pending"
    remediation_plan: Optional[Dict[str, Any]] = None
    scheduled_date: Optional[datetime] = None
    completed_date: Optional[datetime] = None
    created_at: datetime

# In-memory data stores
security_events_db: Dict[str, Dict] = {}
security_policies_db: Dict[str, Dict] = {}
data_classifications_db: Dict[str, Dict] = {}
security_audits_db: Dict[str, Dict] = {}
blocked_ips_db: Dict[str, Dict] = {}
blocked_users_db: Dict[str, Dict] = {}

# Security Service
class SecurityService:
    def __init__(self):
        self.failed_login_attempts = {}
    
    async def log_security_event(self, event_data: SecurityEventCreate) -> SecurityEvent:
        """Log security event with threat analysis"""
        
        event_id = str(uuid.uuid4())
        
        # Analyze for threats
        threat_analysis = await self._analyze_threat(event_data)
        
        # Get geographic info (simulated)
        geo_info = await self._get_geo_info(event_data.ip_address)
        
        event = {
            "id": event_id,
            "tenant_id": event_data.tenant_id,
            "event_type": event_data.event_type,
            "severity": event_data.severity,
            "category": event_data.category,
            "user_id": event_data.user_id,
            "ip_address": event_data.ip_address,
            "user_agent": event_data.user_agent,
            "endpoint": event_data.endpoint,
            "method": event_data.method,
            "request_data": event_data.request_data,
            "response_status": event_data.response_status,
            "error_message": event_data.error_message,
            "country": geo_info.get("country"),
            "city": geo_info.get("city"),
            "created_at": datetime.now(),
            "processed": False
        }
        
        security_events_db[event_id] = event
        
        # Handle threats
        if threat_analysis["is_threat"]:
            await self._handle_threat(event, threat_analysis)
        
        return SecurityEvent(**event)
    
    async def _analyze_threat(self, event_data: SecurityEventCreate) -> Dict[str, Any]:
        """Analyze security event for threats"""
        threats = []
        
        # Check for brute force attacks
        if event_data.event_type == SecurityEventType.LOGIN_FAILED:
            if event_data.user_id:
                key = f"failed_login:{event_data.user_id}"
                attempts = await redis_client.get(key) or "0"
                attempts = int(attempts) + 1
                await redis_client.setex(key, 300, str(attempts))
                
                if attempts > 5:
                    threats.append("brute_force_attack")
        
        # Check for suspicious IPs
        if event_data.ip_address:
            blocked = await redis_client.exists(f"blocked_ip:{event_data.ip_address}")
            if blocked:
                threats.append("blocked_ip_access")
        
        # Check for data exfiltration
        if event_data.event_type == SecurityEventType.DATA_EXPORT:
            key = f"data_export:{event_data.user_id}"
            exports = await redis_client.get(key) or "0"
            exports = int(exports) + 1
            await redis_client.setex(key, 3600, str(exports))
            
            if exports > 10:
                threats.append("data_exfiltration")
        
        return {
            "is_threat": len(threats) > 0,
            "threats": threats,
            "risk_score": min(100, len(threats) * 25)
        }
    
    async def _handle_threat(self, event: Dict[str, Any], threat_analysis: Dict[str, Any]):
        """Handle detected threats"""
        
        for threat in threat_analysis["threats"]:
            if threat == "brute_force_attack":
                await self._handle_brute_force_attack(event)
            elif threat == "data_exfiltration":
                await self._handle_data_exfiltration(event)
            elif threat == "blocked_ip_access":
                await self._handle_blocked_ip_access(event)
    
    async def _handle_brute_force_attack(self, event: Dict[str, Any]):
        """Handle brute force attack"""
        
        # Block IP temporarily
        if event["ip_address"]:
            block_key = f"blocked_ip:{event['ip_address']}"
            await redis_client.setex(block_key, 3600, "brute_force_protection")
            blocked_ips_db[event["ip_address"]] = {
                "reason": "brute_force_attack",
                "blocked_at": datetime.now(),
                "expires_at": datetime.now() + timedelta(hours=1)
            }
        
        # Block user temporarily
        if event["user_id"]:
            block_key = f"blocked_user:{event['user_id']}"
            await redis_client.setex(block_key, 1800, "brute_force_protection")
            blocked_users_db[event["user_id"]] = {
                "reason": "brute_force_attack",
                "blocked_at": datetime.now(),
                "expires_at": datetime.now() + timedelta(minutes=30)
            }
        
        logger.warning(f"Brute force attack detected from IP {event['ip_address']}")
    
    async def _handle_data_exfiltration(self, event: Dict[str, Any]):
        """Handle data exfiltration attempt"""
        
        # Block user immediately
        if event["user_id"]:
            block_key = f"blocked_user:{event['user_id']}"
            await redis_client.setex(block_key, 7200, "data_exfiltration_protection")
            blocked_users_db[event["user_id"]] = {
                "reason": "data_exfiltration",
                "blocked_at": datetime.now(),
                "expires_at": datetime.now() + timedelta(hours=2)
            }
        
        logger.critical(f"Data exfiltration detected by user {event['user_id']}")
    
    async def _handle_blocked_ip_access(self, event: Dict[str, Any]):
        """Handle access from blocked IP"""
        
        logger.critical(f"Blocked IP {event['ip_address']} attempted access")
    
    async def _get_geo_info(self, ip_address: Optional[str]) -> Dict[str, Any]:
        """Get geographic information (simulated)"""
        if not ip_address:
            return {}
        
        # Simulated geo data
        geo_data = {
            "192.168.1.1": {"country": "United States", "city": "New York"},
            "10.0.0.1": {"country": "United States", "city": "San Francisco"},
            "172.16.0.1": {"country": "United Kingdom", "city": "London"}
        }
        
        return geo_data.get(ip_address, {})
    
    async def check_data_access(
        self,
        tenant_id: str,
        user_id: str,
        resource_type: str,
        resource_id: str,
        field_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check data access permissions"""
        
        # Get data classification
        classification = None
        for cls in data_classifications_db.values():
            if (cls["tenant_id"] == tenant_id and
                cls["resource_type"] == resource_type and
                cls["resource_id"] == resource_id and
                (not field_name or cls["field_name"] == field_name)):
                classification = cls
                break
        
        if not classification:
            # Default classification
            classification = {
                "id": str(uuid.uuid4()),
                "sensitivity_level": DataSensitivity.INTERNAL,
                "min_role_level": "employee",
                "compliance_frameworks": []
            }
        
        # Check user role (simplified)
        user_role = "employee"  # Get from user service in real implementation
        
        # Role hierarchy check
        role_hierarchy = {
            "viewer": 1,
            "employee": 2,
            "manager": 3,
            "tenant_admin": 4,
            "super_admin": 5
        }
        
        min_hierarchy = role_hierarchy.get(classification["min_role_level"], 2)
        user_hierarchy = role_hierarchy.get(user_role, 2)
        
        if user_hierarchy < min_hierarchy:
            return {
                "allowed": False,
                "reason": f"Insufficient privileges for {classification['sensitivity_level']} data",
                "classification": classification["sensitivity_level"]
            }
        
        return {
            "allowed": True,
            "classification": classification["sensitivity_level"],
            "compliance_frameworks": classification.get("compliance_frameworks", [])
        }

# Initialize security service
security_service = SecurityService()

# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Security & Compliance Service")
    await initialize_sample_data()
    yield
    logger.info("Shutting down Security & Compliance Service")

app = FastAPI(
    title="Security & Compliance Service",
    description="Enterprise-grade security and compliance framework",
    version="1.0.0",
    lifespan=lifespan
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security middleware
@app.middleware("http")
async def security_middleware(request: Request, call_next):
    """Security middleware for all requests"""
    
    # Get client info
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")
    
    # Check if IP is blocked
    is_blocked = await redis_client.exists(f"blocked_ip:{client_ip}")
    if is_blocked:
        return JSONResponse(
            status_code=403,
            content={"detail": "Access denied: IP address blocked"}
        )
    
    # Process request
    response = await call_next(request)
    
    # Log access
    try:
        # Extract token for user identification
        authorization = request.headers.get("authorization")
        user_id = None
        
        if authorization and authorization.startswith("Bearer "):
            token = authorization.split(" ")[1]
            try:
                payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
                user_id = payload.get("sub")
            except:
                pass
        
        # Log security event
        await security_service.log_security_event(
            SecurityEventCreate(
                tenant_id="default",  # Get from token in real implementation
                event_type=SecurityEventType.DATA_ACCESS,
                severity=ThreatLevel.LOW,
                user_id=user_id,
                ip_address=client_ip,
                user_agent=user_agent,
                endpoint=str(request.url),
                method=request.method,
                response_status=response.status_code
            )
    except Exception as e:
        logger.error(f"Security logging error: {e}")
    
    return response

# Initialize sample data
async def initialize_sample_data():
    """Initialize sample security data"""
    tenant_id = str(uuid.uuid4())
    
    # Sample security policy
    policy_id = str(uuid.uuid4())
    security_policies_db[policy_id] = {
        "id": policy_id,
        "tenant_id": tenant_id,
        "name": "Password Policy",
        "description": "Enterprise password security requirements",
        "policy_type": "password",
        "rules": {
            "min_length": 12,
            "require_uppercase": True,
            "require_lowercase": True,
            "require_numbers": True,
            "require_special_chars": True,
            "max_age_days": 90,
            "history_count": 5
        },
        "conditions": {
            "apply_to_all_users": True
        },
        "actions": ["enforce_on_login", "prompt_change"],
        "priority": 1,
        "is_active": True,
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    # Sample data classification
    classification_id = str(uuid.uuid4())
    data_classifications_db[classification_id] = {
        "id": classification_id,
        "tenant_id": tenant_id,
        "resource_type": "customer",
        "resource_id": str(uuid.uuid4()),
        "field_name": "email",
        "sensitivity_level": DataSensitivity.CONFIDENTIAL,
        "data_category": "pii",
        "min_role_level": "manager",
        "required_approvals": ["data_protection_officer"],
        "compliance_frameworks": [ComplianceFramework.GDPR, ComplianceFramework.CCPA],
        "retention_period_days": 2555,  # 7 years
        "legal_requirements": {
            "gdpr": "special_category_personal_data",
            "ccpa": "personal_information"
        },
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }

# API Endpoints

@app.get("/")
async def root():
    """Security service overview"""
    return {
        "service": "Security & Compliance Service",
        "version": "1.0.0",
        "capabilities": [
            "Security event logging",
            "Threat detection and response",
            "Data classification",
            "Access control",
            "Compliance frameworks",
            "Security monitoring"
        ],
        "timestamp": datetime.now()
    }

@app.get("/health")
async def health_check():
    """Security service health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "blocked_ips": len(blocked_ips_db),
        "blocked_users": len(blocked_users_db),
        "security_events": len(security_events_db),
        "active_policies": len([p for p in security_policies_db.values() if p["is_active"]])
    }

@app.post("/security/events", response_model=SecurityEvent)
async def create_security_event(event_data: SecurityEventCreate):
    """Create security event"""
    event = await security_service.log_security_event(event_data)
    return event

@app.get("/security/events")
async def list_security_events(
    tenant_id: str = Query(...),
    event_type: Optional[SecurityEventType] = None,
    severity: Optional[ThreatLevel] = None,
    limit: int = 100
):
    """List security events with filtering"""
    events = [
        SecurityEvent(**event)
        for event in security_events_db.values()
        if event["tenant_id"] == tenant_id
    ]
    
    # Apply filters
    if event_type:
        events = [e for e in events if e.event_type == event_type]
    
    if severity:
        events = [e for e in events if e.severity == severity]
    
    return {"events": events[:limit]}

@app.post("/security/policies", response_model=SecurityPolicy)
async def create_security_policy(policy_data: SecurityPolicyCreate):
    """Create security policy"""
    policy_id = str(uuid.uuid4())
    policy = {
        "id": policy_id,
        **policy_data.dict(),
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    security_policies_db[policy_id] = policy
    logger.info(f"Security policy created: {policy_data.name}")
    
    return SecurityPolicy(**policy)

@app.get("/security/policies")
async def list_security_policies(tenant_id: str = Query(...)):
    """List security policies"""
    policies = [
        SecurityPolicy(**policy)
        for policy in security_policies_db.values()
        if policy["tenant_id"] == tenant_id
    ]
    
    return {"policies": policies}

@app.post("/security/data-classifications", response_model=DataClassification)
async def create_data_classification(classification_data: DataClassificationCreate):
    """Create data classification"""
    classification_id = str(uuid.uuid4())
    classification = {
        "id": classification_id,
        **classification_data.dict(),
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    data_classifications_db[classification_id] = classification
    logger.info(f"Data classification created: {classification_data.resource_type}")
    
    return DataClassification(**classification)

@app.get("/security/data-classifications")
async def list_data_classifications(
    tenant_id: str = Query(...),
    resource_type: Optional[str] = None,
    sensitivity_level: Optional[DataSensitivity] = None
):
    """List data classifications"""
    classifications = [
        DataClassification(**cls)
        for cls in data_classifications_db.values()
        if cls["tenant_id"] == tenant_id
    ]
    
    # Apply filters
    if resource_type:
        classifications = [c for c in classifications if c.resource_type == resource_type]
    
    if sensitivity_level:
        classifications = [c for c in classifications if c.sensitivity_level == sensitivity_level]
    
    return {"classifications": classifications}

@app.post("/security/check-access")
async def check_data_access_endpoint(
    access_request: Dict[str, Any],
    tenant_id: str = Query(...)
):
    """Check data access permissions"""
    return await security_service.check_data_access(
        tenant_id=tenant_id,
        user_id=access_request.get("user_id"),
        resource_type=access_request.get("resource_type"),
        resource_id=access_request.get("resource_id"),
        field_name=access_request.get("field_name")
    )

@app.get("/security/threats")
async def get_active_threats(tenant_id: str = Query(...)):
    """Get active security threats"""
    
    # Get recent security events with threats
    recent_events = [
        event for event in security_events_db.values()
        if (event["tenant_id"] == tenant_id and
            event["created_at"] > datetime.now() - timedelta(hours=24))
    ]
    
    # Analyze threats
    threats = []
    for event in recent_events:
        threat_analysis = await security_service._analyze_threat(
            SecurityEventCreate(**event)
        )
        if threat_analysis["is_threat"]:
            threats.append({
                "event_id": event["id"],
                "threats": threat_analysis["threats"],
                "risk_score": threat_analysis["risk_score"],
                "timestamp": event["created_at"]
            })
    
    return {"threats": threats}

@app.get("/security/compliance")
async def get_compliance_status(tenant_id: str = Query(...)):
    """Get compliance status"""
    
    # Get data classifications by compliance framework
    gdpr_data = [
        cls for cls in data_classifications_db.values()
        if (cls["tenant_id"] == tenant_id and
            ComplianceFramework.GDPR in cls.get("compliance_frameworks", []))
    ]
    
    soc2_data = [
        cls for cls in data_classifications_db.values()
        if (cls["tenant_id"] == tenant_id and
            ComplianceFramework.SOC2 in cls.get("compliance_frameworks", []))
    ]
    
    # Calculate compliance scores
    total_classifications = len(data_classifications_db)
    gdpr_compliance = (len(gdpr_data) / total_classifications * 100) if total_classifications > 0 else 0
    soc2_compliance = (len(soc2_data) / total_classifications * 100) if total_classifications > 0 else 0
    
    return {
        "compliance_frameworks": {
            "gdpr": {
                "coverage": gdpr_compliance,
                "data_items": len(gdpr_data),
                "status": "compliant" if gdpr_compliance >= 95 else "partial"
            },
            "soc2": {
                "coverage": soc2_compliance,
                "data_items": len(soc2_data),
                "status": "compliant" if soc2_compliance >= 90 else "partial"
            }
        },
        "overall_compliance": (gdpr_compliance + soc2_compliance) / 2,
        "timestamp": datetime.now()
    }

@app.get("/security/analytics")
async def get_security_analytics(tenant_id: str = Query(...)):
    """Get security analytics"""
    
    # Event statistics
    events = [
        event for event in security_events_db.values()
        if event["tenant_id"] == tenant_id
    ]
    
    event_types = {}
    for event in events:
        event_type = event["event_type"]
        event_types[event_type] = event_types.get(event_type, 0) + 1
    
    severity_counts = {}
    for event in events:
        severity = event["severity"]
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    # Recent threats
    recent_threats = [
        event for event in events
        if event["created_at"] > datetime.now() - timedelta(hours=24)
    ]
    
    return {
        "events": {
            "total": len(events),
            "last_24h": len([e for e in events if e["created_at"] > datetime.now() - timedelta(hours=24)]),
            "by_type": event_types,
            "by_severity": severity_counts
        },
        "threats": {
            "active": len(recent_threats),
            "blocked_ips": len(blocked_ips_db),
            "blocked_users": len(blocked_users_db)
        },
        "policies": {
            "total": len(security_policies_db),
            "active": len([p for p in security_policies_db.values() if p["is_active"]])
        },
        "data_classifications": {
            "total": len(data_classifications_db),
            "by_sensitivity": {
                level.value: len([c for c in data_classifications_db.values() 
                              if c["sensitivity_level"] == level])
                for level in DataSensitivity
            }
        },
        "timestamp": datetime.now()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
