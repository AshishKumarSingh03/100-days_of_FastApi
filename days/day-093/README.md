# Day 093 - Authentication & User Management Module

## **Objective**
Implement comprehensive authentication and user management system for the enterprise platform with multi-tenant support, role-based access control, and advanced security features.

## **Authentication Architecture**

### Multi-Tenant Authentication System
```
[Client] -> [API Gateway] -> [Auth Service] -> [Identity Provider]
                                         |
                                    [JWT Tokens] -> [Service Validation]
                                         |
                                   [Redis Session Store]
```

### Authentication Flow
1. **User Registration**: Multi-tenant user creation with tenant validation
2. **Login Process**: Credential validation with JWT token generation
3. **Token Management**: Access/refresh tokens with rotation
4. **Session Management**: Redis-based session storage and invalidation
5. **Authorization**: Role-based permissions with resource-level access control

## **Implementation Components**

### User Management Service
```python
# services/user-management/app/models/user.py
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    username = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100))
    last_name = Column(String(100))
    role = Column(String(50), nullable=False, default="employee")
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    last_login = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="users")
    sessions = relationship("UserSession", back_populates="user")
    permissions = relationship("UserPermission", back_populates="user")
    
    # Multi-tenant unique constraints
    __table_args__ = (
        UniqueConstraint('tenant_id', 'username', name='uq_tenant_username'),
        UniqueConstraint('tenant_id', 'email', name='uq_tenant_email'),
    )

class UserSession(Base):
    __tablename__ = "user_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    session_token = Column(String(255), unique=True, nullable=False)
    refresh_token = Column(String(255), unique=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_accessed = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    is_active = Column(Boolean, default=True)
    
    user = relationship("User", back_populates="sessions")

class UserPermission(Base):
    __tablename__ = "user_permissions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(UUID(as_uuid=True))
    permission = Column(String(50), nullable=False)  # read, write, delete, admin
    granted_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    granted_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    
    user = relationship("User", foreign_keys=[user_id], back_populates="permissions")
    granter = relationship("User", foreign_keys=[granted_by])
```

### Authentication Service
```python
# services/user-management/app/services/auth_service.py
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import jwt
import bcrypt
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.user import User, UserSession
from app.core.security import create_access_token, create_refresh_token
import redis

class AuthService:
    def __init__(self, db: Session, redis_client: redis.Redis):
        self.db = db
        self.redis = redis_client
    
    async def register_user(
        self,
        tenant_id: str,
        username: str,
        email: str,
        password: str,
        role: str = "employee"
    ) -> User:
        """Register new user in tenant"""
        
        # Check if user exists in tenant
        existing_user = self.db.query(User).filter(
            User.tenant_id == tenant_id,
            User.username == username
        ).first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists in tenant"
            )
        
        existing_email = self.db.query(User).filter(
            User.tenant_id == tenant_id,
            User.email == email
        ).first()
        
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists in tenant"
            )
        
        # Create user
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user = User(
            tenant_id=tenant_id,
            username=username,
            email=email,
            password_hash=password_hash,
            role=role
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        # Cache user in Redis
        await self._cache_user(user)
        
        return user
    
    async def authenticate_user(
        self,
        tenant_id: str,
        username: str,
        password: str
    ) -> Dict[str, Any]:
        """Authenticate user and create session"""
        
        # Find user
        user = self.db.query(User).filter(
            User.tenant_id == tenant_id,
            User.username == username,
            User.is_active == True
        ).first()
        
        if not user or not bcrypt.checkpw(password.encode('utf-8'), user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Update last login
        user.last_login = datetime.utcnow()
        self.db.commit()
        
        # Create session
        session_data = await self._create_user_session(user)
        
        return session_data
    
    async def _create_user_session(self, user: User) -> Dict[str, Any]:
        """Create user session with tokens"""
        
        # Create tokens
        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "tenant_id": str(user.tenant_id),
                "username": user.username,
                "role": user.role
            }
        )
        
        refresh_token = create_refresh_token(
            data={"sub": str(user.id)}
        )
        
        # Store session in database
        session = UserSession(
            user_id=user.id,
            session_token=access_token,
            refresh_token=refresh_token,
            expires_at=datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes),
            ip_address="127.0.0.1",  # Get from request
            user_agent="FastAPI-Client"  # Get from request
        )
        
        self.db.add(session)
        self.db.commit()
        
        # Cache session in Redis
        session_key = f"session:{user.id}"
        session_data = {
            "user_id": str(user.id),
            "tenant_id": str(user.tenant_id),
            "username": user.username,
            "role": user.role,
            "access_token": access_token,
            "expires_at": session.expires_at.isoformat()
        }
        
        await self.redis.setex(
            session_key,
            settings.access_token_expire_minutes * 60,
            json.dumps(session_data)
        )
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60,
            "user": {
                "id": str(user.id),
                "username": user.username,
                "email": user.email,
                "role": user.role,
                "tenant_id": str(user.tenant_id)
            }
        }
    
    async def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """Refresh access token"""
        
        # Find session by refresh token
        session = self.db.query(UserSession).filter(
            UserSession.refresh_token == refresh_token,
            UserSession.is_active == True,
            UserSession.expires_at > datetime.utcnow()
        ).first()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        user = session.user
        
        # Create new tokens
        new_access_token = create_access_token(
            data={
                "sub": str(user.id),
                "tenant_id": str(user.tenant_id),
                "username": user.username,
                "role": user.role
            }
        )
        
        new_refresh_token = create_refresh_token(
            data={"sub": str(user.id)}
        )
        
        # Update session
        session.session_token = new_access_token
        session.refresh_token = new_refresh_token
        session.expires_at = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
        session.last_accessed = datetime.utcnow()
        
        self.db.commit()
        
        # Update Redis cache
        session_key = f"session:{user.id}"
        session_data = {
            "user_id": str(user.id),
            "tenant_id": str(user.tenant_id),
            "username": user.username,
            "role": user.role,
            "access_token": new_access_token,
            "expires_at": session.expires_at.isoformat()
        }
        
        await self.redis.setex(
            session_key,
            settings.access_token_expire_minutes * 60,
            json.dumps(session_data)
        )
        
        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60
        }
    
    async def logout_user(self, user_id: str) -> bool:
        """Logout user and invalidate sessions"""
        
        # Deactivate all user sessions
        self.db.query(UserSession).filter(
            UserSession.user_id == user_id,
            UserSession.is_active == True
        ).update({"is_active": False})
        
        self.db.commit()
        
        # Remove from Redis cache
        session_key = f"session:{user_id}"
        await self.redis.delete(session_key)
        
        return True
    
    async def _cache_user(self, user: User):
        """Cache user data in Redis"""
        user_key = f"user:{user.id}"
        user_data = {
            "id": str(user.id),
            "tenant_id": str(user.tenant_id),
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active
        }
        
        await self.redis.setex(user_key, 3600, json.dumps(user_data))
```

### Role-Based Access Control (RBAC)
```python
# services/user-management/app/services/rbac_service.py
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.user import User, UserPermission
from app.core.permissions import Permission

class RBACService:
    def __init__(self, db: Session):
        self.db = db
    
    def check_permission(
        self,
        user: User,
        resource_type: str,
        resource_id: str = None,
        required_permission: str = "read"
    ) -> bool:
        """Check if user has permission for resource"""
        
        # Super admin has all permissions
        if user.role == "super_admin":
            return True
        
        # Tenant admin has tenant-wide permissions
        if user.role == "tenant_admin":
            return True
        
        # Check specific permissions
        permission = self.db.query(UserPermission).filter(
            UserPermission.user_id == user.id,
            UserPermission.resource_type == resource_type,
            UserPermission.permission == required_permission,
            UserPermission.expires_at > datetime.utcnow() if UserPermission.expires_at else True
        ).first()
        
        if permission:
            # Check if permission applies to specific resource
            if resource_id and permission.resource_id:
                return str(permission.resource_id) == resource_id
            return True
        
        # Check role-based permissions
        role_permissions = self._get_role_permissions(user.role)
        return required_permission in role_permissions.get(resource_type, [])
    
    def grant_permission(
        self,
        user_id: str,
        resource_type: str,
        resource_id: str = None,
        permission: str = "read",
        granted_by: str = None,
        expires_at: datetime = None
    ) -> UserPermission:
        """Grant permission to user"""
        
        # Check if granter has permission
        granter = self.db.query(User).filter(User.id == granted_by).first() if granted_by else None
        
        if granter and not self.check_permission(granter, resource_type, resource_id, "admin"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to grant access"
            )
        
        # Create permission
        user_permission = UserPermission(
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
            permission=permission,
            granted_by=granted_by if granter else None,
            expires_at=expires_at
        )
        
        self.db.add(user_permission)
        self.db.commit()
        self.db.refresh(user_permission)
        
        return user_permission
    
    def revoke_permission(
        self,
        user_id: str,
        resource_type: str,
        resource_id: str = None,
        permission: str = None
    ) -> bool:
        """Revoke permission from user"""
        
        query = self.db.query(UserPermission).filter(
            UserPermission.user_id == user_id,
            UserPermission.resource_type == resource_type
        )
        
        if resource_id:
            query = query.filter(UserPermission.resource_id == resource_id)
        
        if permission:
            query = query.filter(UserPermission.permission == permission)
        
        deleted_count = query.delete()
        self.db.commit()
        
        return deleted_count > 0
    
    def get_user_permissions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all permissions for user"""
        
        permissions = self.db.query(UserPermission).filter(
            UserPermission.user_id == user_id,
            UserPermission.expires_at > datetime.utcnow() if UserPermission.expires_at else True
        ).all()
        
        return [
            {
                "resource_type": perm.resource_type,
                "resource_id": str(perm.resource_id) if perm.resource_id else None,
                "permission": perm.permission,
                "granted_at": perm.granted_at,
                "expires_at": perm.expires_at
            }
            for perm in permissions
        ]
    
    def _get_role_permissions(self, role: str) -> Dict[str, List[str]]:
        """Get default permissions for role"""
        
        role_permissions = {
            "super_admin": {
                "*": ["read", "write", "delete", "admin"]
            },
            "tenant_admin": {
                "users": ["read", "write", "delete", "admin"],
                "tenants": ["read"],
                "crm": ["read", "write", "delete", "admin"],
                "inventory": ["read", "write", "delete", "admin"],
                "financial": ["read", "write", "delete", "admin"],
                "hr": ["read", "write", "delete", "admin"]
            },
            "manager": {
                "users": ["read"],
                "crm": ["read", "write"],
                "inventory": ["read", "write"],
                "financial": ["read"],
                "hr": ["read", "write"]
            },
            "employee": {
                "crm": ["read"],
                "inventory": ["read"],
                "financial": ["read"],
                "hr": ["read"]
            },
            "viewer": {
                "*": ["read"]
            }
        }
        
        return role_permissions.get(role, {})
```

## **Security Features**

### Password Security
- **Strong Password Policies**: Minimum length, complexity requirements
- **Password Hashing**: bcrypt with salt
- **Password History**: Prevent reuse of recent passwords
- **Password Expiration**: Force periodic password changes

### Session Security
- **JWT Tokens**: Short-lived access tokens with refresh tokens
- **Token Rotation**: Automatic refresh token rotation
- **Session Invalidation**: Immediate logout on security events
- **Multi-Device Support**: Multiple concurrent sessions per user

### Advanced Security
- **Multi-Factor Authentication**: TOTP and SMS support
- **Account Lockout**: Temporary lock after failed attempts
- **IP Whitelisting**: Restrict access by IP address
- **Device Fingerprinting**: Track and validate devices

## **Real-World Context**
Enterprise authentication systems must handle multi-tenant scenarios, complex permission models, and high security requirements while maintaining performance and scalability.

## **Learning Outcomes**
- Multi-tenant user management
- Advanced authentication patterns
- Role-based access control
- Session management and security
- Enterprise security best practices
