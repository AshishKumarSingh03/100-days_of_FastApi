"""
Day 053 Solution: Advanced API Versioning Strategies
Demonstrates sophisticated API versioning and backward compatibility management.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Versioning Strategies",
    description="Sophisticated API versioning and backward compatibility management demonstration",
    version="1.0.0"
)

# Enums
class VersioningStrategy(str, Enum):
    URL_PATH = "url_path"
    HEADER = "header"
    QUERY_PARAMETER = "query_parameter"
    CONTENT_TYPE = "content_type"
    SUBDOMAIN = "subdomain"

class VersionStatus(str, Enum):
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    SUNSET = "sunset"
    BETA = "beta"

class ChangeType(str, Enum):
    BREAKING = "breaking"
    NON_BREAKING = "non_breaking"
    ADDITIVE = "additive"
    DEPRECATION = "deprecation"

# Models
class APIVersion(BaseModel):
    version: str
    status: VersionStatus
    release_date: datetime = Field(default_factory=datetime.now)
    sunset_date: Optional[datetime] = None
    deprecation_date: Optional[datetime] = None
    description: str
    breaking_changes: List[str] = []
    new_features: List[str] = []
    migration_guide: Optional[str] = None

class VersionChange(BaseModel):
    id: str
    version_from: str
    version_to: str
    change_type: ChangeType
    description: str
    affected_endpoints: List[str]
    migration_required: bool = False
    created_at: datetime = Field(default_factory=datetime.now)

class VersionCompatibility(BaseModel):
    version: str
    compatible_with: List[str]
    incompatible_with: List[str]
    notes: Dict[str, str] = {}

class ClientAdapter(BaseModel):
    client_id: str
    supported_versions: List[str]
    preferred_version: str
    adapter_rules: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.now)

# Version Manager
class VersionManager:
    def __init__(self):
        self.versions = {}
        self.changes = {}
        self.compatibility_matrix = {}
        self.client_adapters = {}
        self.next_change_id = 1
    
    def register_version(self, version: str, status: VersionStatus, description: str,
                        breaking_changes: List[str] = None, new_features: List[str] = None,
                        sunset_date: datetime = None, deprecation_date: datetime = None) -> APIVersion:
        """Register a new API version"""
        api_version = APIVersion(
            version=version,
            status=status,
            description=description,
            breaking_changes=breaking_changes or [],
            new_features=new_features or [],
            sunset_date=sunset_date,
            deprecation_date=deprecation_date
        )
        
        self.versions[version] = api_version
        self._update_compatibility_matrix()
        
        return api_version
    
    def add_change(self, version_from: str, version_to: str, change_type: ChangeType,
                  description: str, affected_endpoints: List[str], migration_required: bool = False) -> str:
        """Add version change record"""
        change_id = f"change_{self.next_change_id:06d}"
        self.next_change_id += 1
        
        change = VersionChange(
            id=change_id,
            version_from=version_from,
            version_to=version_to,
            change_type=change_type,
            description=description,
            affected_endpoints=affected_endpoints,
            migration_required=migration_required
        )
        
        self.changes[change_id] = change
        return change_id
    
    def _update_compatibility_matrix(self):
        """Update version compatibility matrix"""
        versions_list = sorted(self.versions.keys(), key=self._version_key)
        
        for version in versions_list:
            compatible = []
            incompatible = []
            
            for other_version in versions_list:
                if version == other_version:
                    continue
                
                if self._is_compatible(version, other_version):
                    compatible.append(other_version)
                else:
                    incompatible.append(other_version)
            
            self.compatibility_matrix[version] = VersionCompatibility(
                version=version,
                compatible_with=compatible,
                incompatible_with=incompatible,
                notes=self._get_compatibility_notes(version)
            )
    
    def _version_key(self, version_str: str) -> tuple:
        """Convert version string to comparable tuple"""
        # Remove 'v' prefix if present
        clean_version = version_str.lstrip('v')
        parts = clean_version.split('.')
        return tuple(int(part) if part.isdigit() else part for part in parts)
    
    def _is_compatible(self, version1: str, version2: str) -> bool:
        """Check if two versions are compatible"""
        v1_info = self.versions.get(version1)
        v2_info = self.versions.get(version2)
        
        if not v1_info or not v2_info:
            return False
        
        # Same major version is generally compatible
        v1_major = self._get_major_version(version1)
        v2_major = self._get_major_version(version2)
        
        if v1_major == v2_major:
            return True
        
        # Check explicit compatibility rules
        return self._check_explicit_compatibility(version1, version2)
    
    def _get_major_version(self, version: str) -> int:
        """Get major version number"""
        clean_version = version.lstrip('v')
        parts = clean_version.split('.')
        return int(parts[0]) if parts and parts[0].isdigit() else 0
    
    def _check_explicit_compatibility(self, version1: str, version2: str) -> bool:
        """Check explicit compatibility rules"""
        # In real implementation, this would check defined compatibility rules
        # For demo, assume newer versions are backward compatible with older ones
        v1_key = self._version_key(version1)
        v2_key = self._version_key(version2)
        
        return v1_key >= v2_key
    
    def _get_compatibility_notes(self, version: str) -> Dict[str, str]:
        """Get compatibility notes for version"""
        version_info = self.versions.get(version)
        if not version_info:
            return {}
        
        notes = {}
        
        if version_info.breaking_changes:
            notes["breaking_changes"] = f"Contains {len(version_info.breaking_changes)} breaking changes"
        
        if version_info.status == VersionStatus.DEPRECATED:
            notes["deprecated"] = "This version is deprecated"
        
        if version_info.status == VersionStatus.SUNSET:
            notes["sunset"] = "This version has been sunset"
        
        return notes
    
    def get_version_for_client(self, client_id: str, requested_version: str = None) -> str:
        """Get appropriate version for client"""
        adapter = self.client_adapters.get(client_id)
        
        if adapter:
            if requested_version and requested_version in adapter.supported_versions:
                return requested_version
            return adapter.preferred_version
        
        # Default to latest stable version
        stable_versions = [v for v, info in self.versions.items() 
                          if info.status == VersionStatus.ACTIVE]
        
        if stable_versions:
            return max(stable_versions, key=self._version_key)
        
        return max(self.versions.keys(), key=self._version_key)
    
    def register_client_adapter(self, client_id: str, supported_versions: List[str], 
                              preferred_version: str, adapter_rules: Dict[str, Any] = None) -> ClientAdapter:
        """Register client adapter"""
        adapter = ClientAdapter(
            client_id=client_id,
            supported_versions=supported_versions,
            preferred_version=preferred_version,
            adapter_rules=adapter_rules or {}
        )
        
        self.client_adapters[client_id] = adapter
        return adapter
    
    def adapt_request(self, client_id: str, version: str, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt request data for specific version"""
        adapter = self.client_adapters.get(client_id)
        if not adapter:
            return request_data
        
        # Apply version-specific adaptations
        adapted_data = request_data.copy()
        
        # Example adaptations (simplified)
        if version == "v1.0" and "email_address" in adapted_data:
            # v1.0 uses 'email' instead of 'email_address'
            adapted_data["email"] = adapted_data.pop("email_address")
        
        elif version == "v2.0" and "user_name" in adapted_data:
            # v2.0 uses 'username' instead of 'user_name'
            adapted_data["username"] = adapted_data.pop("user_name")
        
        return adapted_data
    
    def adapt_response(self, client_id: str, version: str, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt response data for specific version"""
        adapter = self.client_adapters.get(client_id)
        if not adapter:
            return response_data
        
        # Apply version-specific adaptations
        adapted_data = response_data.copy()
        
        # Example adaptations (simplified)
        if version == "v1.0":
            # v1.0 doesn't include 'created_at' field
            adapted_data.pop("created_at", None)
            # Use 'email' instead of 'email_address'
            if "email_address" in adapted_data:
                adapted_data["email"] = adapted_data.pop("email_address")
        
        elif version == "v2.0":
            # v2.0 includes additional metadata
            adapted_data["api_version"] = "v2.0"
        
        return adapted_data
    
    def get_migration_path(self, from_version: str, to_version: str) -> List[str]:
        """Get migration path between versions"""
        if from_version == to_version:
            return []
        
        # Find changes between versions
        path_changes = []
        
        for change in self.changes.values():
            if (change.version_from == from_version and change.version_to == to_version) or \
               (change.version_from <= from_version and change.version_to >= to_version):
                path_changes.append(change.description)
        
        return path_changes
    
    def get_version_stats(self) -> Dict[str, Any]:
        """Get version statistics"""
        total_versions = len(self.versions)
        active_versions = len([v for v in self.versions.values() if v.status == VersionStatus.ACTIVE])
        deprecated_versions = len([v for v in self.versions.values() if v.status == VersionStatus.DEPRECATED])
        
        breaking_changes_count = len([c for c in self.changes.values() if c.change_type == ChangeType.BREAKING])
        
        return {
            "total_versions": total_versions,
            "active_versions": active_versions,
            "deprecated_versions": deprecated_versions,
            "total_changes": len(self.changes),
            "breaking_changes": breaking_changes,
            "client_adapters": len(self.client_adapters),
            "latest_version": max(self.versions.keys(), key=self._version_key) if self.versions else None
        }

# Initialize version manager
version_manager = VersionManager()

# Register sample versions
version_manager.register_version(
    "v1.0",
    VersionStatus.ACTIVE,
    "Initial API release with basic functionality",
    new_features=["User management", "Basic CRUD operations"]
)

version_manager.register_version(
    "v1.1",
    VersionStatus.ACTIVE,
    "Minor update with additional features",
    new_features=["Email notifications", "User profiles"]
)

version_manager.register_version(
    "v2.0",
    VersionStatus.ACTIVE,
    "Major update with breaking changes",
    breaking_changes=["Changed user model structure", "Updated authentication"],
    new_features=["Advanced search", "File uploads", "Real-time updates"]
)

version_manager.register_version(
    "v3.0",
    VersionStatus.BETA,
    "Next generation API with enhanced features",
    new_features=["GraphQL support", "Advanced analytics", "Machine learning integration"]
)

# Add version changes
version_manager.add_change(
    "v1.0", "v2.0", ChangeType.BREAKING,
    "User model restructure - 'user_name' changed to 'username'",
    ["/users", "/auth/login"], migration_required=True
)

version_manager.add_change(
    "v1.0", "v2.0", ChangeType.BREAKING,
    "Email field renamed from 'email' to 'email_address'",
    ["/users", "/auth/register"], migration_required=True
)

version_manager.add_change(
    "v1.1", "v2.0", ChangeType.ADDITIVE,
    "Added file upload support",
    ["/files"], migration_required=False
)

# API Endpoints
@app.get("/versions")
async def list_versions():
    """List all API versions"""
    return {"versions": [version.dict() for version in version_manager.versions.values()]}

@app.get("/versions/{version}")
async def get_version_info(version: str):
    """Get specific version information"""
    version_info = version_manager.versions.get(version)
    if not version_info:
        raise HTTPException(status_code=404, detail="Version not found")
    
    compatibility = version_manager.compatibility_matrix.get(version)
    
    return {
        "version": version_info.dict(),
        "compatibility": compatibility.dict() if compatibility else None
    }

@app.post("/versions")
async def register_version(version: str, status: VersionStatus, description: str,
                         breaking_changes: List[str] = None, new_features: List[str] = None):
    """Register a new API version"""
    api_version = version_manager.register_version(
        version, status, description, breaking_changes, new_features
    )
    return api_version.dict()

@app.get("/versions/{version}/compatibility")
async def get_version_compatibility(version: str):
    """Get version compatibility information"""
    compatibility = version_manager.compatibility_matrix.get(version)
    if not compatibility:
        raise HTTPException(status_code=404, detail="Version not found")
    
    return compatibility.dict()

@app.post("/changes")
async def add_version_change(version_from: str, version_to: str, change_type: ChangeType,
                          description: str, affected_endpoints: List[str], migration_required: bool = False):
    """Add version change record"""
    change_id = version_manager.add_change(
        version_from, version_to, change_type, description, affected_endpoints, migration_required
    )
    return {"change_id": change_id, "message": "Change recorded successfully"}

@app.get("/changes")
async def list_changes(version_from: str = None, version_to: str = None):
    """List version changes"""
    changes = list(version_manager.changes.values())
    
    if version_from:
        changes = [c for c in changes if c.version_from == version_from]
    
    if version_to:
        changes = [c for c in changes if c.version_to == version_to]
    
    return {"changes": [change.dict() for change in changes]}

@app.post("/clients/{client_id}/adapter")
async def register_client_adapter(client_id: str, supported_versions: List[str], 
                                preferred_version: str, adapter_rules: Dict[str, Any] = None):
    """Register client adapter"""
    adapter = version_manager.register_client_adapter(
        client_id, supported_versions, preferred_version, adapter_rules
    )
    return adapter.dict()

@app.get("/clients/{client_id}/version")
async def get_client_version(client_id: str, requested_version: str = None):
    """Get appropriate version for client"""
    version = version_manager.get_version_for_client(client_id, requested_version)
    return {"client_id": client_id, "recommended_version": version}

@app.post("/migrate/{from_version}/{to_version}")
async def get_migration_path(from_version: str, to_version: str):
    """Get migration path between versions"""
    path = version_manager.get_migration_path(from_version, to_version)
    return {
        "from_version": from_version,
        "to_version": to_version,
        "migration_steps": path,
        "requires_migration": len(path) > 0
    }

@app.get("/stats")
async def get_version_stats():
    """Get version statistics"""
    return version_manager.get_version_stats()

# Version-specific endpoints (demonstration)
@app.get("/v1/users")
async def get_users_v1():
    """Get users - v1.0"""
    users = [
        {"id": 1, "user_name": "john", "email": "john@example.com"},
        {"id": 2, "user_name": "jane", "email": "jane@example.com"}
    ]
    return {"users": users, "version": "v1.0"}

@app.get("/v2/users")
async def get_users_v2():
    """Get users - v2.0 (with breaking changes)"""
    users = [
        {"id": 1, "username": "john", "email_address": "john@example.com", "created_at": "2023-01-01"},
        {"id": 2, "username": "jane", "email_address": "jane@example.com", "created_at": "2023-01-02"}
    ]
    return {"users": users, "version": "v2.0"}

# Demo endpoints
@app.post("/demo/setup-client-adapters")
async def setup_client_adapters():
    """Setup demo client adapters"""
    
    adapters = []
    
    # Mobile app adapter
    mobile_adapter = version_manager.register_client_adapter(
        "mobile_app_v1",
        supported_versions=["v1.0", "v1.1"],
        preferred_version="v1.1",
        adapter_rules={"platform": "mobile", "min_version": "v1.0"}
    )
    adapters.append(mobile_adapter)
    
    # Web app adapter
    web_adapter = version_manager.register_client_adapter(
        "web_app_v2",
        supported_versions=["v2.0"],
        preferred_version="v2.0",
        adapter_rules={"platform": "web", "min_version": "v2.0"}
    )
    adapters.append(web_adapter)
    
    # Enterprise client adapter
    enterprise_adapter = version_manager.register_client_adapter(
        "enterprise_client",
        supported_versions=["v1.1", "v2.0", "v3.0"],
        preferred_version="v2.0",
        adapter_rules={"platform": "enterprise", "min_version": "v1.1"}
    )
    adapters.append(enterprise_adapter)
    
    return {
        "message": "Client adapters setup completed",
        "adapters": [adapter.dict() for adapter in adapters],
        "total_adapters": len(adapters)
    }

@app.post("/demo/test-version-adaptation")
async def test_version_adaptation():
    """Test version adaptation functionality"""
    
    # Setup client adapter
    version_manager.register_client_adapter(
        "test_client",
        supported_versions=["v1.0", "v2.0"],
        preferred_version="v2.0"
    )
    
    # Test request adaptation
    test_requests = [
        {"version": "v1.0", "data": {"user_name": "john", "email": "john@example.com"}},
        {"version": "v2.0", "data": {"username": "john", "email_address": "john@example.com"}}
    ]
    
    adaptation_results = []
    
    for test_req in test_requests:
        adapted_request = version_manager.adapt_request(
            "test_client", test_req["version"], test_req["data"]
        )
        
        adaptation_results.append({
            "original_version": test_req["version"],
            "original_data": test_req["data"],
            "adapted_data": adapted_request
        })
    
    # Test response adaptation
    test_response = {"id": 1, "username": "john", "email_address": "john@example.com", "created_at": "2023-01-01"}
    
    response_adaptations = []
    for version in ["v1.0", "v2.0"]:
        adapted_response = version_manager.adapt_response(
            "test_client", version, test_response
        )
        
        response_adaptations.append({
            "version": version,
            "original_response": test_response,
            "adapted_response": adapted_response
        })
    
    return {
        "message": "Version adaptation test completed",
        "request_adaptations": adaptation_results,
        "response_adaptations": response_adaptations
    }

@app.post("/demo/test-migration-paths")
async def test_migration_paths():
    """Test migration paths between versions"""
    
    migration_tests = [
        {"from": "v1.0", "to": "v2.0"},
        {"from": "v1.1", "to": "v2.0"},
        {"from": "v2.0", "to": "v3.0"},
        {"from": "v1.0", "to": "v3.0"}
    ]
    
    results = []
    
    for test in migration_tests:
        path = version_manager.get_migration_path(test["from"], test["to"])
        results.append({
            "from_version": test["from"],
            "to_version": test["to"],
            "migration_steps": path,
            "requires_migration": len(path) > 0,
            "step_count": len(path)
        })
    
    return {
        "message": "Migration path test completed",
        "results": results
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Versioning Strategies",
        "versioning_strategies": [s.value for s in VersioningStrategy],
        "version_statuses": [s.value for s in VersionStatus],
        "change_types": [t.value for t in ChangeType],
        "endpoints": {
            "versions": {
                "list": "GET /versions",
                "get": "GET /versions/{version}",
                "register": "POST /versions",
                "compatibility": "GET /versions/{version}/compatibility"
            },
            "changes": {
                "list": "GET /changes",
                "add": "POST /changes"
            },
            "clients": {
                "register_adapter": "POST /clients/{client_id}/adapter",
                "get_version": "GET /clients/{client_id}/version"
            },
            "migration": {
                "get_path": "POST /migrate/{from_version}/{to_version}"
            },
            "stats": "GET /stats"
        },
        "demo": {
            "setup_adapters": "/demo/setup-client-adapters",
            "test_adaptation": "/demo/test-version-adaptation",
            "test_migration": "/demo/test-migration-paths"
        },
        "features": [
            "Multiple versioning strategies",
            "Backward compatibility management",
            "Client adapters",
            "Request/response adaptation",
            "Migration path generation",
            "Compatibility matrix",
            "Version lifecycle management"
        ],
        "versioning_concepts": {
            "semantic_versioning": "Use semantic versioning (MAJOR.MINOR.PATCH)",
            "backward_compatibility": "Maintain compatibility with older versions",
            "deprecation_policy": "Clear deprecation and sunset policies",
            "migration_guides": "Provide clear migration documentation"
        },
        "strategies_comparison": {
            "url_path": "/v1/users, /v2/users",
            "header": "Accept: application/vnd.api+json;version=1",
            "query_param": "/users?version=1",
            "content_type": "Content-Type: application/vnd.api.v1+json",
            "subdomain": "v1.api.example.com"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
