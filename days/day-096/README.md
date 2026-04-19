# Day 096 - Advanced Security & Compliance

## **Objective**
Implement enterprise-grade security measures, compliance frameworks, and security monitoring for the ERP system to meet regulatory requirements and protect sensitive business data.

## **Security Architecture**

### Defense in Depth Strategy
```
[Internet] -> [WAF] -> [API Gateway] -> [Authentication] -> [Authorization] -> [Business Logic] -> [Database]
                     |              |                 |                |                   |
                [DDoS Protection]  [Rate Limiting]   [Encryption]     [Audit Logging]   [Data Encryption]
                     |              |                 |                |                   |
               [SIEM/SOAR]       [API Security]    [Device Mgmt]   [Data Classification]  [Audit Logging]
```

### Security Layers
1. **Network Security**: WAF, DDoS protection, network segmentation
2. **Application Security**: Authentication, authorization, input validation
3. **Data Security**: Encryption at rest and in transit, data masking
4. **Monitoring**: SIEM, threat detection, security analytics
5. **Compliance**: GDPR, SOC2, HIPAA, industry regulations

## **Implementation Components**

### Security Service
```python
# services/security-service/app/models/security.py
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

class SecurityEvent(Base):
    __tablename__ = "security_events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Event Details
    event_type = Column(String(100), nullable=False)  # login, logout, access_denied, data_access
    severity = Column(String(20), nullable=False)  # low, medium, high, critical
    category = Column(String(50))  # authentication, authorization, data, network
    
    # Context Information
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    ip_address = Column(String(45))
    user_agent = Column(Text)
    endpoint = Column(String(255))
    method = Column(String(10))
    
    # Event Data
    request_data = Column(JSON)
    response_status = Column(Integer)
    error_message = Column(Text)
    
    # Geographic Information
    country = Column(String(100))
    city = Column(String(100))
    latitude = Column(String(20))
    longitude = Column(String(20))
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)
    
    # Relationships
    user = relationship("User")

class SecurityPolicy(Base):
    __tablename__ = "security_policies"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Policy Details
    name = Column(String(255), nullable=False)
    description = Column(Text)
    policy_type = Column(String(100), nullable=False)  # password, session, access, data
    
    # Policy Configuration
    rules = Column(JSON, nullable=False)
    conditions = Column(JSON)
    actions = Column(JSON)
    
    # Status
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=0)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))

class DataClassification(Base):
    __tablename__ = "data_classifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Classification Details
    resource_type = Column(String(100), nullable=False)  # customer, financial, hr, inventory
    resource_id = Column(UUID(as_uuid=True))
    field_name = Column(String(255))
    
    # Classification Levels
    sensitivity_level = Column(String(50), nullable=False)  # public, internal, confidential, restricted
    data_category = Column(String(100))  # pii, financial, health, proprietary
    
    # Access Requirements
    min_role_level = Column(String(50))
    required_approvals = Column(ARRAY(String))
    retention_period_days = Column(Integer)
    
    # Compliance Information
    compliance_frameworks = Column(ARRAY(String))  # gdpr, soc2, hipaa, pci_dss
    legal_requirements = Column(JSON)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    classified_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))

class SecurityAudit(Base):
    __tablename__ = "security_audits"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Audit Details
    audit_type = Column(String(100), nullable=False)  # access_review, compliance_check, security_scan
    scope = Column(String(255))  # user_access, data_access, system_configuration
    
    # Audit Results
    findings = Column(JSON)
    risk_score = Column(Integer)  # 0-100
    compliance_score = Column(Integer)  # 0-100
    
    # Recommendations
    recommendations = Column(JSON)
    remediation_plan = Column(JSON)
    
    # Status
    status = Column(String(50), default="pending")  # pending, in_progress, completed, overdue
    
    # Metadata
    scheduled_date = Column(DateTime)
    completed_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
```

### Security Service Implementation
```python
# services/security-service/app/services/security_service.py
from typing import Dict, Any, List, Optional
import hashlib
import hmac
import jwt
import geoip2.database
from datetime import datetime, timedelta
import asyncio
import aiohttp
from app.models.security import SecurityEvent, SecurityPolicy, DataClassification

class SecurityService:
    def __init__(self, db: Session, redis_client):
        self.db = db
        self.redis = redis_client
        self.geoip_reader = None
        
        # Load GeoIP database
        try:
            self.geoip_reader = geoip2.database.Reader('GeoLite2-City.mmdb')
        except:
            logger.warning("GeoIP database not found")
    
    async def log_security_event(
        self,
        event_type: str,
        severity: str,
        tenant_id: str,
        user_id: Optional[str] = None,
        request_data: Optional[Dict[str, Any]] = None,
        **kwargs
    ):
        """Log security event with analysis"""
        
        # Get geographic information
        geo_info = await self._get_geo_info(kwargs.get('ip_address'))
        
        # Analyze event for threats
        threat_analysis = await self._analyze_threat(event_type, request_data, user_id, kwargs.get('ip_address'))
        
        # Create security event
        event = SecurityEvent(
            tenant_id=tenant_id,
            event_type=event_type,
            severity=severity,
            category=kwargs.get('category'),
            user_id=user_id,
            ip_address=kwargs.get('ip_address'),
            user_agent=kwargs.get('user_agent'),
            endpoint=kwargs.get('endpoint'),
            method=kwargs.get('method'),
            request_data=request_data,
            response_status=kwargs.get('response_status'),
            error_message=kwargs.get('error_message'),
            country=geo_info.get('country'),
            city=geo_info.get('city'),
            latitude=geo_info.get('latitude'),
            longitude=geo_info.get('longitude')
        )
        
        self.db.add(event)
        self.db.commit()
        
        # Check for immediate threats
        if threat_analysis['is_threat']:
            await self._handle_threat(event, threat_analysis)
        
        # Update security metrics
        await self._update_security_metrics(tenant_id, event_type, severity)
        
        return event
    
    async def enforce_security_policy(
        self,
        tenant_id: str,
        policy_type: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Enforce security policies"""
        
        # Get active policies
        policies = self.db.query(SecurityPolicy).filter(
            SecurityPolicy.tenant_id == tenant_id,
            SecurityPolicy.policy_type == policy_type,
            SecurityPolicy.is_active == True
        ).order_by(SecurityPolicy.priority.desc()).all()
        
        # Evaluate policies
        for policy in policies:
            result = await self._evaluate_policy(policy, context)
            
            if not result['allowed']:
                # Log policy violation
                await self.log_security_event(
                    event_type="policy_violation",
                    severity="high",
                    tenant_id=tenant_id,
                    user_id=context.get('user_id'),
                    request_data={
                        "policy_name": policy.name,
                        "violation_reason": result['reason'],
                        "context": context
                    }
                )
                
                return {
                    "allowed": False,
                    "policy_name": policy.name,
                    "reason": result['reason'],
                    "actions": policy.actions
                }
        
        return {"allowed": True}
    
    async def check_data_access(
        self,
        tenant_id: str,
        user_id: str,
        resource_type: str,
        resource_id: str,
        field_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check data access permissions and classification"""
        
        # Get data classification
        classification = self.db.query(DataClassification).filter(
            DataClassification.tenant_id == tenant_id,
            DataClassification.resource_type == resource_type,
            DataClassification.resource_id == resource_id,
            DataClassification.field_name == field_name if field_name else True
        ).first()
        
        if not classification:
            # Default classification
            classification = DataClassification(
                tenant_id=tenant_id,
                resource_type=resource_type,
                resource_id=resource_id,
                field_name=field_name,
                sensitivity_level="internal",
                min_role_level="employee"
            )
        
        # Check user permissions
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"allowed": False, "reason": "User not found"}
        
        # Role-based access check
        if not self._check_role_access(user.role, classification):
            await self.log_security_event(
                event_type="access_denied",
                severity="medium",
                tenant_id=tenant_id,
                user_id=user_id,
                request_data={
                    "resource_type": resource_type,
                    "resource_id": resource_id,
                    "field_name": field_name,
                    "sensitivity_level": classification.sensitivity_level
                }
            )
            
            return {
                "allowed": False,
                "reason": f"Insufficient privileges for {classification.sensitivity_level} data"
            }
        
        # Check additional requirements
        if classification.required_approvals:
            approval_status = await self._check_approvals(user_id, classification.required_approvals)
            if not approval_status['approved']:
                return {
                    "allowed": False,
                    "reason": "Required approvals not obtained",
                    "missing_approvals": approval_status['missing']
                }
        
        return {
            "allowed": True,
            "classification": classification.sensitivity_level,
            "compliance_frameworks": classification.compliance_frameworks
        }
```

## **Real-World Context**
Enterprise security requires comprehensive protection across multiple layers, continuous monitoring, and strict compliance with various regulatory frameworks while maintaining business functionality.

## **Learning Outcomes**
- Enterprise security architecture
- Threat detection and response
- Data classification and protection
- Compliance frameworks (GDPR, SOC2, HIPAA)
- Security monitoring and analytics
- Incident response procedures
