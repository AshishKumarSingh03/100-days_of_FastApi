"""
Day 026 Solution: API Versioning & Backward Compatibility
Demonstrates API versioning strategies and backward compatibility.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.routing import APIRoute
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum
import inspect

app = FastAPI(
    title="API Versioning & Backward Compatibility",
    description="Multi-version API with backward compatibility",
    version="1.0.0"
)

# Enums
class APIVersion(str, Enum):
    V1 = "v1"
    V2 = "v2"
    V3 = "v3"

class VersioningStrategy(str, Enum):
    URL_PATH = "url_path"
    HEADER = "header"
    QUERY_PARAM = "query_param"
    CONTENT_TYPE = "content_type"

# Models for different API versions

# V1 Models (Legacy)
class UserV1(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    created_at: str  # String format in v1

class CreateUserV1(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None

# V2 Models (Enhanced)
class UserV2(BaseModel):
    id: int
    username: str
    email: str
    profile: Dict[str, Any]  # Nested profile in v2
    created_at: datetime  # DateTime object in v2
    last_login: Optional[datetime] = None
    is_active: bool = True

class CreateUserV2(BaseModel):
    username: str
    email: str
    profile: Dict[str, Any] = {}
    is_active: bool = True

# V3 Models (Latest)
class UserV3(BaseModel):
    id: str  # UUID in v3
    username: str
    email: str
    profile: Dict[str, Any]
    preferences: Dict[str, Any] = {}
    created_at: datetime
    last_login: Optional[datetime] = None
    is_active: bool = True
    version: str = "v3"

class CreateUserV3(BaseModel):
    username: str
    email: str
    profile: Dict[str, Any] = {}
    preferences: Dict[str, Any] = {}
    is_active: bool = True

# Response Models
class APIResponse(BaseModel):
    data: Any
    version: str
    timestamp: datetime
    deprecated: Optional[bool] = False
    deprecation_notice: Optional[str] = None

class ErrorDetail(BaseModel):
    code: str
    message: str
    field: Optional[str] = None

# Mock Data Store
class UserDataStore:
    def __init__(self):
        self.users = {}
        self.next_id = 1
    
    def create_user_v1(self, user_data: CreateUserV1) -> UserV1:
        """Create user with v1 format"""
        user_id = self.next_id
        self.next_id += 1
        
        user = UserV1(
            id=user_id,
            username=user_data.username,
            email=user_data.email,
            full_name=user_data.full_name,
            created_at=datetime.now().isoformat()
        )
        
        self.users[user_id] = user
        return user
    
    def create_user_v2(self, user_data: CreateUserV2) -> UserV2:
        """Create user with v2 format"""
        user_id = self.next_id
        self.next_id += 1
        
        user = UserV2(
            id=user_id,
            username=user_data.username,
            email=user_data.email,
            profile=user_data.profile,
            created_at=datetime.now(),
            is_active=user_data.is_active
        )
        
        self.users[user_id] = user
        return user
    
    def create_user_v3(self, user_data: CreateUserV3) -> UserV3:
        """Create user with v3 format"""
        import uuid
        user_uuid = str(uuid.uuid4())
        
        user = UserV3(
            id=user_uuid,
            username=user_data.username,
            email=user_data.email,
            profile=user_data.profile,
            preferences=user_data.preferences,
            created_at=datetime.now(),
            is_active=user_data.is_active
        )
        
        # Store with string key for UUID
        self.users[user_uuid] = user
        return user
    
    def get_user_v1(self, user_id: int) -> Optional[UserV1]:
        """Get user in v1 format"""
        user = self.users.get(user_id)
        if user and isinstance(user, UserV1):
            return user
        return None
    
    def get_user_v2(self, user_id: int) -> Optional[UserV2]:
        """Get user in v2 format"""
        user = self.users.get(user_id)
        if user and isinstance(user, UserV2):
            return user
        return None
    
    def get_user_v3(self, user_id: str) -> Optional[UserV3]:
        """Get user in v3 format"""
        user = self.users.get(user_id)
        if user and isinstance(user, UserV3):
            return user
        return None

# Version Adapters (for backward compatibility)
class VersionAdapter:
    @staticmethod
    def v1_to_v2(user_v1: UserV1) -> UserV2:
        """Convert v1 user to v2 format"""
        return UserV2(
            id=user_v1.id,
            username=user_v1.username,
            email=user_v1.email,
            profile={
                "full_name": user_v1.full_name,
                "legacy_format": True
            },
            created_at=datetime.fromisoformat(user_v1.created_at),
            is_active=True
        )
    
    @staticmethod
    def v2_to_v3(user_v2: UserV2) -> UserV3:
        """Convert v2 user to v3 format"""
        return UserV3(
            id=str(user_v2.id),  # Convert int ID to string UUID
            username=user_v2.username,
            email=user_v2.email,
            profile=user_v2.profile,
            preferences={},
            created_at=user_v2.created_at,
            last_login=user_v2.last_login,
            is_active=user_v2.is_active
        )
    
    @staticmethod
    def v3_to_v2(user_v3: UserV3) -> UserV2:
        """Convert v3 user to v2 format (for backward compatibility)"""
        try:
            # Try to convert UUID string back to int for v2 compatibility
            user_id = int(user_v3.id.split('-')[0], 16) % 1000000
        except:
            user_id = 999999  # Fallback ID
        
        return UserV2(
            id=user_id,
            username=user_v3.username,
            email=user_v3.email,
            profile=user_v3.profile,
            created_at=user_v3.created_at,
            last_login=user_v3.last_login,
            is_active=user_v3.is_active
        )

# Initialize data store
data_store = UserDataStore()

# API Versioning Router Factory
def create_versioned_router(version: APIVersion):
    """Create a versioned API router"""
    from fastapi import APIRouter
    
    router = APIRouter(prefix=f"/{version.value}", tags=[f"API {version.value}"])
    
    if version == APIVersion.V1:
        @router.post("/users", response_model=APIResponse)
        async def create_user_v1(user_data: CreateUserV1):
            """Create user (v1)"""
            user = data_store.create_user_v1(user_data)
            return APIResponse(
                data=user.dict(),
                version="v1",
                timestamp=datetime.now()
            )
        
        @router.get("/users/{user_id}", response_model=APIResponse)
        async def get_user_v1(user_id: int):
            """Get user (v1)"""
            user = data_store.get_user_v1(user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            return APIResponse(
                data=user.dict(),
                version="v1",
                timestamp=datetime.now()
            )
    
    elif version == APIVersion.V2:
        @router.post("/users", response_model=APIResponse)
        async def create_user_v2(user_data: CreateUserV2):
            """Create user (v2)"""
            user = data_store.create_user_v2(user_data)
            return APIResponse(
                data=user.dict(),
                version="v2",
                timestamp=datetime.now()
            )
        
        @router.get("/users/{user_id}", response_model=APIResponse)
        async def get_user_v2(user_id: int):
            """Get user (v2)"""
            user = data_store.get_user_v2(user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            return APIResponse(
                data=user.dict(),
                version="v2",
                timestamp=datetime.now()
            )
        
        @router.get("/users/{user_id}/v1-compat", response_model=APIResponse)
        async def get_user_v1_compatible(user_id: int):
            """Get user in v1 format for backward compatibility"""
            user = data_store.get_user_v2(user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            # Convert to v1 format
            user_v1 = UserV1(
                id=user.id,
                username=user.username,
                email=user.email,
                full_name=user.profile.get("full_name"),
                created_at=user.created_at.isoformat()
            )
            
            return APIResponse(
                data=user_v1.dict(),
                version="v2",
                timestamp=datetime.now(),
                deprecated=True,
                deprecation_notice="This endpoint provides v1 compatibility and will be removed in v4"
            )
    
    elif version == APIVersion.V3:
        @router.post("/users", response_model=APIResponse)
        async def create_user_v3(user_data: CreateUserV3):
            """Create user (v3)"""
            user = data_store.create_user_v3(user_data)
            return APIResponse(
                data=user.dict(),
                version="v3",
                timestamp=datetime.now()
            )
        
        @router.get("/users/{user_id}", response_model=APIResponse)
        async def get_user_v3(user_id: str):
            """Get user (v3)"""
            user = data_store.get_user_v3(user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            return APIResponse(
                data=user.dict(),
                version="v3",
                timestamp=datetime.now()
            )
        
        @router.get("/users/{user_id}/v2-compat", response_model=APIResponse)
        async def get_user_v2_compatible(user_id: str):
            """Get user in v2 format for backward compatibility"""
            user = data_store.get_user_v3(user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            # Convert to v2 format
            user_v2 = VersionAdapter.v3_to_v2(user)
            
            return APIResponse(
                data=user_v2.dict(),
                version="v3",
                timestamp=datetime.now(),
                deprecated=True,
                deprecation_notice="This endpoint provides v2 compatibility and will be removed in v4"
            )
    
    return router

# Create versioned routers
v1_router = create_versioned_router(APIVersion.V1)
v2_router = create_versioned_router(APIVersion.V2)
v3_router = create_versioned_router(APIVersion.V3)

# Include versioned routers
app.include_router(v1_router)
app.include_router(v2_router)
app.include_router(v3_router)

# Version negotiation middleware
@app.middleware("http")
async def version_negotiation_middleware(request: Request, call_next):
    """Middleware for API version negotiation"""
    
    # Check for version in header
    api_version = request.headers.get("API-Version")
    
    # Check for version in query parameter
    if not api_version:
        api_version = request.query_params.get("version")
    
    # Check for version in content type
    if not api_version:
        content_type = request.headers.get("content-type", "")
        if "application/vnd.api+json;version=" in content_type:
            api_version = content_type.split("version=")[1].split(";")[0]
    
    # Add version to request state
    if api_version:
        request.state.version = api_version
    
    response = await call_next(request)
    
    # Add version headers to response
    response.headers["API-Version"] = api_version or "unspecified"
    response.headers["Supported-Versions"] = "v1, v2, v3"
    
    return response

# Unified endpoints with version negotiation
@app.get("/users/{user_id}")
async def get_user_unified(user_id: Union[int, str], request: Request):
    """Unified endpoint with version negotiation"""
    
    # Determine version from request
    version = getattr(request.state, "version", "v3")  # Default to latest
    
    if version == "v1":
        if isinstance(user_id, str):
            raise HTTPException(status_code=400, detail="v1 expects integer user ID")
        
        user = data_store.get_user_v1(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return APIResponse(
            data=user.dict(),
            version="v1",
            timestamp=datetime.now()
        )
    
    elif version == "v2":
        if isinstance(user_id, str):
            raise HTTPException(status_code=400, detail="v2 expects integer user ID")
        
        user = data_store.get_user_v2(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return APIResponse(
            data=user.dict(),
            version="v2",
            timestamp=datetime.now()
        )
    
    elif version == "v3":
        if isinstance(user_id, int):
            raise HTTPException(status_code=400, detail="v3 expects string user ID")
        
        user = data_store.get_user_v3(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return APIResponse(
            data=user.dict(),
            version="v3",
            timestamp=datetime.now()
        )
    
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported version: {version}")

# Version information endpoint
@app.get("/versions")
async def get_version_info():
    """Get API version information"""
    return {
        "current_versions": {
            "v1": {
                "status": "deprecated",
                "deprecation_date": "2024-01-01",
                "removal_date": "2024-06-01",
                "features": ["basic_user_crud"]
            },
            "v2": {
                "status": "stable",
                "features": ["enhanced_user_crud", "profile_object", "last_login"]
            },
            "v3": {
                "status": "latest",
                "features": ["uuid_ids", "preferences", "enhanced_profiles"]
            }
        },
        "versioning_strategies": {
            "url_path": "/v1/users, /v2/users, /v3/users",
            "header": "API-Version: v1",
            "query_param": "?version=v1",
            "content_type": "Content-Type: application/vnd.api+json;version=v1"
        },
        "migration_guide": {
            "v1_to_v2": "Convert full_name to profile object",
            "v2_to_v3": "Convert integer IDs to UUID strings"
        }
    }

# Demo endpoints
@app.post("/demo/create-sample-users")
async def create_sample_users():
    """Create sample users across all versions"""
    
    # Create v1 user
    v1_user = data_store.create_user_v1(CreateUserV1(
        username="alice_v1",
        email="alice@example.com",
        full_name="Alice Johnson"
    ))
    
    # Create v2 user
    v2_user = data_store.create_user_v2(CreateUserV2(
        username="bob_v2",
        email="bob@example.com",
        profile={"full_name": "Bob Smith", "age": 30}
    ))
    
    # Create v3 user
    v3_user = data_store.create_user_v3(CreateUserV3(
        username="charlie_v3",
        email="charlie@example.com",
        profile={"full_name": "Charlie Brown", "age": 25},
        preferences={"theme": "dark", "notifications": True}
    ))
    
    return {
        "message": "Sample users created",
        "v1_user": v1_user.dict(),
        "v2_user": v2_user.dict(),
        "v3_user": v3_user.dict(),
        "version_differences": {
            "v1": "String dates, flat structure",
            "v2": "DateTime objects, nested profile",
            "v3": "UUID IDs, preferences object"
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "API Versioning & Backward Compatibility",
        "available_versions": [v.value for v in APIVersion],
        "versioning_strategies": [s.value for s in VersioningStrategy],
        "endpoints": {
            "versioned": "/v1/users, /v2/users, /v3/users",
            "unified": "/users/{user_id}",
            "version_info": "/versions",
            "demo": "/demo/create-sample-users"
        },
        "features": [
            "Multiple versioning strategies",
            "Backward compatibility",
            "Version negotiation",
            "Data format adapters",
            "Deprecation warnings"
        ],
        "headers": {
            "API-Version": "Specify API version",
            "Supported-Versions": "List all supported versions"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
