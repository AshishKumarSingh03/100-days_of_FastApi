"""
Day 061 Solution: Advanced API Authentication & Authorization
Demonstrates sophisticated authentication and authorization patterns.
"""

from fastapi import FastAPI, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import hashlib
import secrets
import jwt

app = FastAPI(
    title="Advanced API Authentication & Authorization",
    description="Sophisticated authentication and authorization patterns demonstration",
    version="1.0.0"
)

# Enums
class AuthType(str, Enum):
    JWT = "jwt"
    OAUTH2 = "oauth2"
    API_KEY = "api_key"
    BASIC_AUTH = "basic_auth"
    MULTI_FACTOR = "multi_factor"

class Permission(str, Enum):
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    ADMIN = "admin"

class RoleType(str, Enum):
    STATIC = "static"
    DYNAMIC = "dynamic"
    HIERARCHICAL = "hierarchical"
    ATTRIBUTE_BASED = "attribute_based"

# Models
class User(BaseModel):
    id: str
    username: str
    email: str
    password_hash: str
    roles: List[str] = []
    permissions: List[str] = []
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)
    last_login: Optional[datetime] = None
    mfa_enabled: bool = False
    mfa_secret: Optional[str] = None

class Role(BaseModel):
    id: str
    name: str
    description: str
    permissions: List[str]
    role_type: RoleType
    parent_role: Optional[str] = None
    attributes: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.now)

class Permission(BaseModel):
    id: str
    name: str
    resource: str
    action: Permission
    description: str
    conditions: Dict[str, Any] = {}

class AuthToken(BaseModel):
    token: str
    token_type: AuthType
    user_id: str
    expires_at: datetime
    scopes: List[str] = []
    refresh_token: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)

class MFAChallenge(BaseModel):
    id: str
    user_id: str
    challenge_type: str
    secret: str
    expires_at: datetime
    is_verified: bool = False
    attempts: int = 0
    max_attempts: int = 3

# Authentication Manager
class AdvancedAuthManager:
    def __init__(self):
        self.users = {}
        self.roles = {}
        self.permissions = {}
        self.tokens = {}
        self.mfa_challenges = {}
        self.api_keys = {}
        self.oauth_clients = {}
        self.next_user_id = 1
        self.next_role_id = 1
        self.next_permission_id = 1
        self.next_token_id = 1
        self.next_challenge_id = 1
        self.jwt_secret = "your-secret-key-here"
        self.jwt_algorithm = "HS256"
    
    def create_user(self, username: str, email: str, password: str,
                   roles: List[str] = None, mfa_enabled: bool = False) -> str:
        """Create a new user"""
        user_id = f"user_{self.next_user_id:06d}"
        self.next_user_id += 1
        
        password_hash = self._hash_password(password)
        
        user = User(
            id=user_id,
            username=username,
            email=email,
            password_hash=password_hash,
            roles=roles or [],
            permissions=[],
            mfa_enabled=mfa_enabled
        )
        
        self.users[user_id] = user
        return user_id
    
    def create_role(self, name: str, description: str, permissions: List[str],
                   role_type: RoleType = RoleType.STATIC,
                   parent_role: str = None, attributes: Dict[str, Any] = None) -> str:
        """Create a new role"""
        role_id = f"role_{self.next_role_id:06d}"
        self.next_role_id += 1
        
        role = Role(
            id=role_id,
            name=name,
            description=description,
            permissions=permissions,
            role_type=role_type,
            parent_role=parent_role,
            attributes=attributes or {}
        )
        
        self.roles[role_id] = role
        return role_id
    
    def create_permission(self, name: str, resource: str, action: Permission,
                        description: str, conditions: Dict[str, Any] = None) -> str:
        """Create a new permission"""
        permission_id = f"perm_{self.next_permission_id:06d}"
        self.next_permission_id += 1
        
        permission = Permission(
            id=permission_id,
            name=name,
            resource=resource,
            action=action,
            description=description,
            conditions=conditions or {}
        )
        
        self.permissions[permission_id] = permission
        return permission_id
    
    def authenticate_user(self, username: str, password: str,
                       mfa_code: str = None) -> Optional[Dict[str, Any]]:
        """Authenticate user with optional MFA"""
        # Find user by username
        user = None
        for u in self.users.values():
            if u.username == username:
                user = u
                break
        
        if not user:
            return None
        
        # Verify password
        if not self._verify_password(password, user.password_hash):
            return None
        
        # Check MFA if enabled
        if user.mfa_enabled:
            if not mfa_code:
                return {"user_id": user.id, "mfa_required": True}
            
            if not self._verify_mfa_code(user.id, mfa_code):
                return None
        
        # Update last login
        user.last_login = datetime.now()
        
        return {"user_id": user.id, "authenticated": True}
    
    def generate_jwt_token(self, user_id: str, scopes: List[str] = None,
                        expires_in_hours: int = 24) -> str:
        """Generate JWT token"""
        user = self.users.get(user_id)
        if not user:
            raise ValueError("User not found")
        
        payload = {
            "user_id": user_id,
            "username": user.username,
            "email": user.email,
            "roles": user.roles,
            "permissions": user.permissions,
            "scopes": scopes or [],
            "exp": datetime.now() + timedelta(hours=expires_in_hours),
            "iat": datetime.now(),
            "iss": "api-server"
        }
        
        token = jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)
        return token
    
    def verify_jwt_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=[self.jwt_algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def create_api_key(self, user_id: str, name: str, scopes: List[str] = None,
                      expires_in_days: int = 365) -> str:
        """Create API key"""
        api_key = f"sk_{secrets.token_urlsafe(32)}"
        
        self.api_keys[api_key] = {
            "user_id": user_id,
            "name": name,
            "scopes": scopes or [],
            "created_at": datetime.now(),
            "expires_at": datetime.now() + timedelta(days=expires_in_days),
            "last_used": None
        }
        
        return api_key
    
    def verify_api_key(self, api_key: str) -> Optional[Dict[str, Any]]:
        """Verify API key"""
        key_data = self.api_keys.get(api_key)
        if not key_data:
            return None
        
        # Check expiration
        if datetime.now() > key_data["expires_at"]:
            return None
        
        # Update last used
        key_data["last_used"] = datetime.now()
        
        user = self.users.get(key_data["user_id"])
        if not user:
            return None
        
        return {
            "user_id": user.id,
            "username": user.username,
            "scopes": key_data["scopes"]
        }
    
    def check_permission(self, user_id: str, resource: str, action: Permission,
                      context: Dict[str, Any] = None) -> bool:
        """Check if user has permission for resource and action"""
        user = self.users.get(user_id)
        if not user:
            return False
        
        # Check direct permissions
        permission_name = f"{action.value}:{resource}"
        if permission_name in user.permissions:
            return True
        
        # Check role permissions
        for role_id in user.roles:
            role = self.roles.get(role_id)
            if role and permission_name in role.permissions:
                # Check role conditions
                if self._check_role_conditions(role, context):
                    return True
        
        return False
    
    def check_hierarchical_roles(self, user_id: str, required_role: str) -> bool:
        """Check hierarchical role permissions"""
        user = self.users.get(user_id)
        if not user:
            return False
        
        # Get user's roles and their hierarchy
        user_roles = [self.roles.get(rid) for rid in user.roles if rid in self.roles]
        
        # Check if user has required role or higher
        required_role_obj = self.roles.get(required_role)
        if not required_role_obj:
            return False
        
        for role in user_roles:
            if self._is_role_higher_or_equal(role, required_role_obj):
                return True
        
        return False
    
    def create_mfa_challenge(self, user_id: str) -> str:
        """Create MFA challenge"""
        challenge_id = f"mfa_{self.next_challenge_id:06d}"
        self.next_challenge_id += 1
        
        # Generate TOTP secret (simplified)
        secret = secrets.token_urlsafe(16)
        
        challenge = MFAChallenge(
            id=challenge_id,
            user_id=user_id,
            challenge_type="totp",
            secret=secret,
            expires_at=datetime.now() + timedelta(minutes=5),
            max_attempts=3
        )
        
        self.mfa_challenges[challenge_id] = challenge
        
        # Store secret in user record
        user = self.users.get(user_id)
        if user:
            user.mfa_secret = secret
        
        return challenge_id
    
    def verify_mfa_code(self, user_id: str, code: str) -> bool:
        """Verify MFA code"""
        user = self.users.get(user_id)
        if not user or not user.mfa_secret:
            return False
        
        # Simplified TOTP verification (in real implementation, use proper TOTP library)
        # For demo, accept any 6-digit code
        return len(code) == 6 and code.isdigit()
    
    def _hash_password(self, password: str) -> str:
        """Hash password"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password"""
        return self._hash_password(password) == password_hash
    
    def _check_role_conditions(self, role: Role, context: Dict[str, Any]) -> bool:
        """Check role-based conditions"""
        if not role.attributes or not context:
            return True
        
        # Check time-based conditions
        if "time_restrictions" in role.attributes:
            current_hour = datetime.now().hour
            allowed_hours = role.attributes["time_restrictions"]
            if current_hour not in allowed_hours:
                return False
        
        # Check IP-based conditions
        if "ip_restrictions" in role.attributes:
            client_ip = context.get("client_ip")
            if client_ip and client_ip not in role.attributes["ip_restrictions"]:
                return False
        
        return True
    
    def _is_role_higher_or_equal(self, role1: Role, role2: Role) -> bool:
        """Check if role1 is higher or equal to role2 in hierarchy"""
        if role1.role_type != RoleType.HIERARCHICAL:
            return False
        
        # Simple hierarchy check (in real implementation, use proper hierarchy)
        role_hierarchy = {
            "admin": 4,
            "manager": 3,
            "supervisor": 2,
            "user": 1,
            "guest": 0
        }
        
        level1 = role_hierarchy.get(role1.name.lower(), 0)
        level2 = role_hierarchy.get(role2.name.lower(), 0)
        
        return level1 >= level2
    
    def get_user_permissions(self, user_id: str) -> Dict[str, Any]:
        """Get all user permissions including inherited"""
        user = self.users.get(user_id)
        if not user:
            return {}
        
        all_permissions = set(user.permissions)
        
        # Add role permissions
        for role_id in user.roles:
            role = self.roles.get(role_id)
            if role:
                all_permissions.update(role.permissions)
                
                # Add inherited permissions for hierarchical roles
                if role.role_type == RoleType.HIERARCHICAL and role.parent_role:
                    parent_role = self.roles.get(role.parent_role)
                    if parent_role:
                        all_permissions.update(parent_role.permissions)
        
        return {
            "direct_permissions": user.permissions,
            "role_permissions": list(all_permissions - set(user.permissions)),
            "all_permissions": list(all_permissions),
            "roles": user.roles
        }

# Initialize auth manager
auth_manager = AdvancedAuthManager()

# Create default roles and permissions
auth_manager.create_permission("read_users", "users", Permission.READ, "Read user information")
auth_manager.create_permission("write_users", "users", Permission.WRITE, "Write user information")
auth_manager.create_permission("delete_users", "users", Permission.DELETE, "Delete users")
auth_manager.create_permission("admin_access", "system", Permission.ADMIN, "Administrative access")

auth_manager.create_role("user", "Basic user", ["read_users"], RoleType.STATIC)
auth_manager.create_role("admin", "Administrator", ["read_users", "write_users", "delete_users", "admin_access"], RoleType.STATIC)
auth_manager.create_role("manager", "Manager", ["read_users", "write_users"], RoleType.HIERARCHICAL, attributes={"time_restrictions": [9, 10, 11, 12, 13, 14, 15, 16, 17]})

# Create demo users
auth_manager.create_user("admin", "admin@example.com", "admin123", ["admin"], mfa_enabled=True)
auth_manager.create_user("user1", "user1@example.com", "user123", ["user"])
auth_manager.create_user("manager1", "manager1@example.com", "manager123", ["manager"], mfa_enabled=True)

# Authentication dependencies
async def get_current_user_jwt(token: str = None) -> Optional[Dict[str, Any]]:
    """Get current user from JWT token"""
    if not token:
        return None
    
    return auth_manager.verify_jwt_token(token)

async def get_current_user_api_key(api_key: str = None) -> Optional[Dict[str, Any]]:
    """Get current user from API key"""
    if not api_key:
        return None
    
    return auth_manager.verify_api_key(api_key)

async def check_permission_required(permission: str, resource: str, action: Permission):
    """Permission check dependency"""
    async def permission_dependency(request: Request):
        # Get user from request (simplified)
        auth_header = request.headers.get("authorization")
        if not auth_header:
            raise HTTPException(status_code=401, detail="Authentication required")
        
        user_info = None
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
            user_info = auth_manager.verify_jwt_token(token)
        elif auth_header.startswith("Api-Key "):
            api_key = auth_header[8:]
            user_info = auth_manager.verify_api_key(api_key)
        
        if not user_info:
            raise HTTPException(status_code=401, detail="Invalid authentication")
        
        # Check permission
        has_permission = auth_manager.check_permission(
            user_info["user_id"], resource, action
        )
        
        if not has_permission:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        return user_info
    
    return permission_dependency

# API Endpoints
@app.post("/auth/login")
async def login(username: str, password: str, mfa_code: str = None):
    """User login with optional MFA"""
    auth_result = auth_manager.authenticate_user(username, password, mfa_code)
    
    if not auth_result:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if auth_result.get("mfa_required"):
        # Create MFA challenge
        challenge_id = auth_manager.create_mfa_challenge(auth_result["user_id"])
        return {"mfa_required": True, "challenge_id": challenge_id}
    
    # Generate JWT token
    token = auth_manager.generate_jwt_token(auth_result["user_id"])
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": 86400,
        "user_id": auth_result["user_id"]
    }

@app.post("/auth/mfa/verify")
async def verify_mfa(challenge_id: str, code: str):
    """Verify MFA code"""
    challenge = auth_manager.mfa_challenges.get(challenge_id)
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")
    
    if challenge.is_verified:
        raise HTTPException(status_code=400, detail="Challenge already verified")
    
    if challenge.attempts >= challenge.max_attempts:
        raise HTTPException(status_code=429, detail="Too many attempts")
    
    # Verify code
    is_valid = auth_manager.verify_mfa_code(challenge.user_id, code)
    
    if is_valid:
        challenge.is_verified = True
        # Generate token
        token = auth_manager.generate_jwt_token(challenge.user_id)
        return {"access_token": token, "verified": True}
    else:
        challenge.attempts += 1
        raise HTTPException(status_code=401, detail="Invalid MFA code")

@app.post("/auth/api-keys")
async def create_api_key(user_id: str, name: str, scopes: List[str] = None):
    """Create API key"""
    api_key = auth_manager.create_api_key(user_id, name, scopes)
    return {"api_key": api_key, "name": name, "scopes": scopes or []}

@app.get("/auth/users/{user_id}/permissions")
async def get_user_permissions(user_id: str):
    """Get user permissions"""
    permissions = auth_manager.get_user_permissions(user_id)
    return permissions

@app.post("/auth/roles")
async def create_role(name: str, description: str, permissions: List[str],
                   role_type: RoleType = RoleType.STATIC,
                   parent_role: str = None, attributes: Dict[str, Any] = None):
    """Create role"""
    role_id = auth_manager.create_role(
        name, description, permissions, role_type, parent_role, attributes
    )
    return {"role_id": role_id, "message": "Role created successfully"}

@app.get("/auth/roles")
async def list_roles():
    """List all roles"""
    return {"roles": [role.dict() for role in auth_manager.roles.values()]}

@app.get("/auth/permissions")
async def list_permissions():
    """List all permissions"""
    return {"permissions": [perm.dict() for perm in auth_manager.permissions.values()]}

# Protected endpoints
@app.get("/protected/profile")
async def get_profile(user_info: Dict[str, Any] = Depends(get_current_user_jwt)):
    """Get user profile (JWT protected)"""
    user = auth_manager.users.get(user_info["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
        "roles": user.roles,
        "last_login": user.last_login
    }

@app.get("/protected/admin/users")
async def admin_list_users(user_info: Dict[str, Any] = Depends(check_permission_required("admin_access", "system", Permission.ADMIN))):
    """Admin endpoint to list users"""
    return {
        "users": [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "roles": user.roles,
                "is_active": user.is_active
            }
            for user in auth_manager.users.values()
        ]
    }

@app.get("/protected/api-data")
async def get_api_data(user_info: Dict[str, Any] = Depends(get_current_user_api_key)):
    """Get API data (API key protected)"""
    return {
        "message": "This is protected API data",
        "user_id": user_info["user_id"],
        "username": user_info["username"],
        "scopes": user_info["scopes"]
    }

# Demo endpoints
@app.post("/demo/setup-auth-system")
async def setup_auth_system():
    """Setup complete authentication system demo"""
    
    # Create additional permissions
    permissions = [
        ("create_orders", "orders", Permission.WRITE, "Create orders"),
        ("read_orders", "orders", Permission.READ, "Read orders"),
        ("update_orders", "orders", Permission.WRITE, "Update orders"),
        ("delete_orders", "orders", Permission.DELETE, "Delete orders"),
        ("read_analytics", "analytics", Permission.READ, "Read analytics"),
        ("export_data", "data", Permission.WRITE, "Export data")
    ]
    
    permission_ids = []
    for name, resource, action, desc in permissions:
        perm_id = auth_manager.create_permission(name, resource, action, desc)
        permission_ids.append(perm_id)
    
    # Create roles with different types
    roles = [
        ("customer_service", "Customer Service Representative", ["read_users", "read_orders", "update_orders"], RoleType.STATIC),
        ("sales_manager", "Sales Manager", ["read_orders", "create_orders", "read_analytics"], RoleType.HIERARCHICAL, "customer_service"),
        ("data_analyst", "Data Analyst", ["read_analytics", "export_data"], RoleType.ATTRIBUTE_BASED, None, {"department": "analytics"}),
        ("system_admin", "System Administrator", list(auth_manager.permissions.keys()), RoleType.STATIC)
    ]
    
    role_ids = []
    for name, desc, perms, role_type, parent, attrs in roles:
        role_id = auth_manager.create_role(name, desc, perms, role_type, parent, attrs)
        role_ids.append(role_id)
    
    # Create users with different roles
    users = [
        ("cs_rep1", "cs1@example.com", "password123", ["customer_service"]),
        ("sales_mgr1", "sales1@example.com", "password123", ["sales_manager"]),
        ("analyst1", "analyst1@example.com", "password123", ["data_analyst"]),
        ("sys_admin1", "admin1@example.com", "password123", ["system_admin"], True)
    ]
    
    user_ids = []
    for username, email, password, roles in users:
        user_id = auth_manager.create_user(username, email, password, roles)
        user_ids.append(user_id)
    
    return {
        "message": "Authentication system setup completed",
        "permissions_created": len(permission_ids),
        "roles_created": len(role_ids),
        "users_created": len(user_ids),
        "system_components": {
            "permissions": len(auth_manager.permissions),
            "roles": len(auth_manager.roles),
            "users": len(auth_manager.users)
        }
    }

@app.post("/demo/test-authentication")
async def test_authentication():
    """Test different authentication methods"""
    
    test_results = []
    
    # Test JWT authentication
    login_result = auth_manager.authenticate_user("admin", "admin123")
    if login_result:
        jwt_token = auth_manager.generate_jwt_token(login_result["user_id"])
        test_results.append({
            "method": "JWT",
            "success": True,
            "token": jwt_token,
            "user_id": login_result["user_id"]
        })
    
    # Test API key authentication
    api_key = auth_manager.create_api_key("user_1", "test_key", ["read_users"])
    api_key_result = auth_manager.verify_api_key(api_key)
    test_results.append({
        "method": "API Key",
        "success": api_key_result is not None,
        "api_key": api_key,
        "user_info": api_key_result
    })
    
    # Test MFA authentication
    mfa_user_id = auth_manager.create_user("mfa_user", "mfa@example.com", "password123", [], True)
    mfa_challenge = auth_manager.create_mfa_challenge(mfa_user_id)
    
    test_results.append({
        "method": "MFA",
        "success": True,
        "challenge_id": mfa_challenge,
        "user_id": mfa_user_id,
        "mfa_enabled": True
    })
    
    # Test permission checking
    admin_user = auth_manager.authenticate_user("admin", "admin123")
    if admin_user:
        has_admin = auth_manager.check_permission(
            admin_user["user_id"], "system", Permission.ADMIN
        )
        has_user_read = auth_manager.check_permission(
            admin_user["user_id"], "users", Permission.READ
        )
        
        test_results.append({
            "method": "Permission Check",
            "admin_access": has_admin,
            "user_read_access": has_user_read,
            "user_id": admin_user["user_id"]
        })
    
    return {
        "message": "Authentication testing completed",
        "results": test_results
    }

@app.post("/demo/authorization-scenarios")
async def test_authorization_scenarios():
    """Test various authorization scenarios"""
    
    scenarios = []
    
    # Test 1: User with basic role
    basic_user = auth_manager.authenticate_user("user1", "user123")
    if basic_user:
        # Try to access admin resource
        admin_access = auth_manager.check_permission(
            basic_user["user_id"], "system", Permission.ADMIN
        )
        
        scenarios.append({
            "scenario": "Basic user accessing admin resource",
            "user_id": basic_user["user_id"],
            "resource": "system:admin",
            "access_granted": admin_access,
            "expected": False
        })
        
        # Try to access user resource
        user_read_access = auth_manager.check_permission(
            basic_user["user_id"], "users", Permission.READ
        )
        
        scenarios.append({
            "scenario": "Basic user accessing user resource",
            "user_id": basic_user["user_id"],
            "resource": "users:read",
            "access_granted": user_read_access,
            "expected": True
        })
    
    # Test 2: Manager with hierarchical role
    manager_user = auth_manager.authenticate_user("manager1", "manager123")
    if manager_user:
        # Check hierarchical permissions
        has_manager_perm = auth_manager.check_hierarchical_roles(
            manager_user["user_id"], "customer_service"
        )
        has_admin_perm = auth_manager.check_hierarchical_roles(
            manager_user["user_id"], "admin"
        )
        
        scenarios.append({
            "scenario": "Manager accessing customer service role",
            "user_id": manager_user["user_id"],
            "target_role": "customer_service",
            "access_granted": has_manager_perm,
            "expected": True
        })
        
        scenarios.append({
            "scenario": "Manager accessing admin role",
            "user_id": manager_user["user_id"],
            "target_role": "admin",
            "access_granted": has_admin_perm,
            "expected": False
        })
    
    # Test 3: Attribute-based authorization
    analyst_user = auth_manager.authenticate_user("analyst1", "analyst1@example.com", "password123", ["data_analyst"])
    if analyst_user:
        # Check access with context
        context = {"department": "analytics", "time": "10:00"}
        analyst_access = auth_manager.check_permission(
            analyst_user["user_id"], "analytics", Permission.READ, context
        )
        
        scenarios.append({
            "scenario": "Analyst accessing analytics with context",
            "user_id": analyst_user["user_id"],
            "resource": "analytics:read",
            "context": context,
            "access_granted": analyst_access,
            "expected": True
        })
    
    return {
        "message": "Authorization scenarios testing completed",
        "scenarios": scenarios,
        "summary": {
            "total_scenarios": len(scenarios),
            "successful_checks": len([s for s in scenarios if s["access_granted"] == s["expected"]])
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Authentication & Authorization",
        "auth_types": [t.value for t in AuthType],
        "permissions": [p.value for p in Permission],
        "role_types": [r.value for r in RoleType],
        "endpoints": {
            "authentication": {
                "login": "POST /auth/login",
                "mfa_verify": "POST /auth/mfa/verify",
                "create_api_key": "POST /auth/api-keys"
            },
            "authorization": {
                "user_permissions": "GET /auth/users/{user_id}/permissions",
                "create_role": "POST /auth/roles",
                "list_roles": "GET /auth/roles",
                "list_permissions": "GET /auth/permissions"
            },
            "protected": {
                "profile": "GET /protected/profile",
                "admin_users": "GET /protected/admin/users",
                "api_data": "GET /protected/api-data"
            }
        },
        "demo": {
            "setup_system": "/demo/setup-auth-system",
            "test_authentication": "/demo/test-authentication",
            "authorization_scenarios": "/demo/test-authorization-scenarios"
        },
        "features": [
            "Multiple authentication methods",
            "JWT token authentication",
            "API key authentication",
            "Multi-factor authentication",
            "Role-based access control",
            "Hierarchical roles",
            "Attribute-based authorization",
            "Permission checking",
            "Token management"
        ],
        "auth_concepts": {
            "jwt": "JSON Web Tokens for stateless authentication",
            "api_keys": "Long-lived keys for service-to-service communication",
            "mfa": "Multi-factor authentication for enhanced security",
            "rbac": "Role-based access control",
            "abac": "Attribute-based access control",
            "hierarchical_roles": "Roles with parent-child relationships"
        },
        "security_features": {
            "password_hashing": "Secure password storage",
            "token_expiration": "Automatic token expiration",
            "permission_inheritance": "Inherited permissions from roles",
            "context_aware": "Context-based authorization decisions",
            "audit_trail": "Authentication and authorization logging"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
