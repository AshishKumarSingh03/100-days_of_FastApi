"""
Day 050 Solution: Advanced API Architecture Patterns
Demonstrates comprehensive API architecture patterns and best practices.
"""

from fastapi import FastAPI, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio
import uuid

app = FastAPI(
    title="Advanced API Architecture Patterns",
    description="Comprehensive API architecture patterns and best practices demonstration",
    version="1.0.0"
)

# Enums
class ArchitecturePattern(str, Enum):
    MICROSERVICES = "microservices"
    MONOLITH = "monolith"
    SERVERLESS = "serverless"
    EVENT_DRIVEN = "event_driven"
    CQRS = "cqrs"
    HEXAGONAL = "hexagonal"

class DataAccessPattern(str, Enum):
    REPOSITORY = "repository"
    UNIT_OF_WORK = "unit_of_work"
    DATA_MAPPER = "data_mapper"
    ACTIVE_RECORD = "active_record"

class CachingPattern(str, Enum):
    CACHE_ASIDE = "cache_aside"
    READ_THROUGH = "read_through"
    WRITE_THROUGH = "write_through"
    WRITE_BEHIND = "write_behind"

# Models
class Service(BaseModel):
    id: str
    name: str
    version: str
    pattern: ArchitecturePattern
    endpoints: List[str]
    dependencies: List[str] = []
    health_check_url: str
    created_at: datetime = Field(default_factory=datetime.now)

class APIGateway(BaseModel):
    id: str
    name: str
    routes: List[Dict[str, Any]]
    rate_limiting: Dict[str, int] = {}
    authentication_required: bool = True
    load_balancing: str = "round_robin"

class CircuitBreaker(BaseModel):
    service_id: str
    state: str = "closed"  # closed, open, half_open
    failure_count: int = 0
    success_count: int = 0
    threshold: int = 5
    timeout: int = 60
    last_failure: Optional[datetime] = None

class APIVersion(BaseModel):
    version: str
    status: str = "active"  # active, deprecated, sunset
    sunset_date: Optional[datetime] = None
    migration_guide: Optional[str] = None
    breaking_changes: List[str] = []

# Repository Pattern
class Repository:
    def __init__(self):
        self.data = {}
        self.next_id = 1
    
    def create(self, item: Dict[str, Any]) -> str:
        """Create new item"""
        item_id = f"item_{self.next_id:06d}"
        self.next_id += 1
        item["id"] = item_id
        item["created_at"] = datetime.now()
        self.data[item_id] = item
        return item_id
    
    def get(self, item_id: str) -> Optional[Dict[str, Any]]:
        """Get item by ID"""
        return self.data.get(item_id)
    
    def update(self, item_id: str, updates: Dict[str, Any]) -> bool:
        """Update item"""
        if item_id not in self.data:
            return False
        
        self.data[item_id].update(updates)
        self.data[item_id]["updated_at"] = datetime.now()
        return True
    
    def delete(self, item_id: str) -> bool:
        """Delete item"""
        if item_id in self.data:
            del self.data[item_id]
            return True
        return False
    
    def list(self, filters: Dict[str, Any] = None, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """List items with filters"""
        items = list(self.data.values())
        
        if filters:
            for key, value in filters.items():
                items = [item for item in items if item.get(key) == value]
        
        # Apply pagination
        items = items[offset:offset + limit]
        return items

# Unit of Work Pattern
class UnitOfWork:
    def __init__(self):
        self.repositories = {}
        self.committed = False
    
    def get_repository(self, name: str) -> Repository:
        """Get repository by name"""
        if name not in self.repositories:
            self.repositories[name] = Repository()
        return self.repositories[name]
    
    def commit(self):
        """Commit all changes"""
        # In real implementation, this would commit to database
        self.committed = True
    
    def rollback(self):
        """Rollback all changes"""
        # In real implementation, this would rollback database transaction
        self.committed = False

# Service Layer
class UserService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow
        self.user_repo = uow.get_repository("users")
    
    async def create_user(self, user_data: Dict[str, Any]) -> str:
        """Create user with business logic"""
        # Business validation
        if "email" in user_data and "@" not in user_data["email"]:
            raise ValueError("Invalid email format")
        
        # Create user
        user_id = self.user_repo.create(user_data)
        
        # Additional business logic
        user = self.user_repo.get(user_id)
        user["status"] = "active"
        user["created_by"] = "system"
        
        return user_id
    
    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user with additional logic"""
        user = self.user_repo.get(user_id)
        
        if user:
            # Add computed fields
            user["is_premium"] = user.get("plan") == "premium"
            user["account_age_days"] = (datetime.now() - user["created_at"]).days
        
        return user

# Command Query Responsibility Segregation (CQRS)
class Command:
    def __init__(self, command_type: str, data: Dict[str, Any]):
        self.id = str(uuid.uuid4())
        self.type = command_type
        self.data = data
        self.timestamp = datetime.now()

class Query:
    def __init__(self, query_type: str, parameters: Dict[str, Any]):
        self.id = str(uuid.uuid4())
        self.type = query_type
        self.parameters = parameters
        self.timestamp = datetime.now()

class CommandHandler:
    def __init__(self):
        self.handlers = {}
    
    def register_handler(self, command_type: str, handler):
        """Register command handler"""
        self.handlers[command_type] = handler
    
    async def handle(self, command: Command) -> Any:
        """Handle command"""
        if command.type not in self.handlers:
            raise ValueError(f"No handler for command type: {command.type}")
        
        return await self.handlers[command.type](command.data)

class QueryHandler:
    def __init__(self):
        self.handlers = {}
    
    def register_handler(self, query_type: str, handler):
        """Register query handler"""
        self.handlers[query_type] = handler
    
    async def handle(self, query: Query) -> Any:
        """Handle query"""
        if query.type not in self.handlers:
            raise ValueError(f"No handler for query type: {query.type}")
        
        return await self.handlers[query.type](query.parameters)

# Event Sourcing
class Event:
    def __init__(self, event_type: str, aggregate_id: str, data: Dict[str, Any]):
        self.id = str(uuid.uuid4())
        self.type = event_type
        self.aggregate_id = aggregate_id
        self.data = data
        self.timestamp = datetime.now()
        self.version = 1

class EventStore:
    def __init__(self):
        self.events = []
        self.snapshots = {}
    
    def save_event(self, event: Event):
        """Save event"""
        self.events.append(event)
    
    def get_events(self, aggregate_id: str, from_version: int = 0) -> List[Event]:
        """Get events for aggregate"""
        return [e for e in self.events if e.aggregate_id == aggregate_id and e.version > from_version]
    
    def create_snapshot(self, aggregate_id: str, state: Dict[str, Any], version: int):
        """Create snapshot"""
        self.snapshots[aggregate_id] = {
            "state": state,
            "version": version,
            "timestamp": datetime.now()
        }

# API Architecture Manager
class APIArchitectureManager:
    def __init__(self):
        self.services = {}
        self.gateways = {}
        self.circuit_breakers = {}
        self.versions = {}
        self.uow = UnitOfWork()
        self.command_handler = CommandHandler()
        self.query_handler = QueryHandler()
        self.event_store = EventStore()
        
        # Initialize CQRS handlers
        self._initialize_cqrs_handlers()
    
    def _initialize_cqrs_handlers(self):
        """Initialize CQRS command and query handlers"""
        
        # Command handlers
        async def create_user_command(data):
            user_service = UserService(self.uow)
            user_id = await user_service.create_user(data)
            self.uow.commit()
            
            # Save event
            event = Event("UserCreated", user_id, data)
            self.event_store.save_event(event)
            
            return {"user_id": user_id}
        
        async def update_user_command(data):
            user_repo = self.uow.get_repository("users")
            success = user_repo.update(data["user_id"], data["updates"])
            self.uow.commit()
            
            if success:
                event = Event("UserUpdated", data["user_id"], data["updates"])
                self.event_store.save_event(event)
            
            return {"success": success}
        
        # Query handlers
        async def get_user_query(params):
            user_repo = self.uow.get_repository("users")
            user = user_repo.get(params["user_id"])
            return user
        
        async def list_users_query(params):
            user_repo = self.uow.get_repository("users")
            users = user_repo.list(params.get("filters", {}), params.get("limit", 100), params.get("offset", 0))
            return users
        
        # Register handlers
        self.command_handler.register_handler("CreateUser", create_user_command)
        self.command_handler.register_handler("UpdateUser", update_user_command)
        self.query_handler.register_handler("GetUser", get_user_query)
        self.query_handler.register_handler("ListUsers", list_users_query)
    
    def register_service(self, name: str, version: str, pattern: ArchitecturePattern, 
                       endpoints: List[str], dependencies: List[str] = None):
        """Register a service"""
        service_id = str(uuid.uuid4())
        
        service = Service(
            id=service_id,
            name=name,
            version=version,
            pattern=pattern,
            endpoints=endpoints,
            dependencies=dependencies or [],
            health_check_url=f"/health/{service_id}"
        )
        
        self.services[service_id] = service
        self.circuit_breakers[service_id] = CircuitBreaker(service_id=service_id)
        
        return service_id
    
    def create_api_gateway(self, name: str, routes: List[Dict[str, Any]], 
                         rate_limiting: Dict[str, int] = None):
        """Create API gateway"""
        gateway_id = str(uuid.uuid4())
        
        gateway = APIGateway(
            id=gateway_id,
            name=name,
            routes=routes,
            rate_limiting=rate_limiting or {},
            authentication_required=True,
            load_balancing="round_robin"
        )
        
        self.gateways[gateway_id] = gateway
        return gateway_id
    
    async def execute_command(self, command_type: str, data: Dict[str, Any]) -> Any:
        """Execute CQRS command"""
        command = Command(command_type, data)
        return await self.command_handler.handle(command)
    
    async def execute_query(self, query_type: str, parameters: Dict[str, Any]) -> Any:
        """Execute CQRS query"""
        query = Query(query_type, parameters)
        return await self.query_handler.handle(query)
    
    def get_service_health(self, service_id: str) -> Dict[str, Any]:
        """Get service health status"""
        circuit_breaker = self.circuit_breakers.get(service_id)
        service = self.services.get(service_id)
        
        if not service or not circuit_breaker:
            return {"status": "unknown", "message": "Service not found"}
        
        return {
            "service_id": service_id,
            "service_name": service.name,
            "circuit_breaker_state": circuit_breaker.state,
            "failure_count": circuit_breaker.failure_count,
            "success_count": circuit_breaker.success_count,
            "status": "healthy" if circuit_breaker.state == "closed" else "unhealthy"
        }

# Initialize architecture manager
architecture_manager = APIArchitectureManager()

# API Endpoints
@app.post("/architecture/services")
async def register_service(name: str, version: str, pattern: ArchitecturePattern,
                        endpoints: List[str], dependencies: List[str] = None):
    """Register a microservice"""
    service_id = architecture_manager.register_service(
        name, version, pattern, endpoints, dependencies
    )
    return {"service_id": service_id, "message": "Service registered successfully"}

@app.get("/architecture/services")
async def list_services():
    """List all registered services"""
    services = list(architecture_manager.services.values())
    return {"services": [service.dict() for service in services]}

@app.get("/architecture/services/{service_id}/health")
async def get_service_health(service_id: str):
    """Get service health status"""
    health = architecture_manager.get_service_health(service_id)
    return health

@app.post("/architecture/gateways")
async def create_gateway(name: str, routes: List[Dict[str, Any]], 
                      rate_limiting: Dict[str, int] = None):
    """Create API gateway"""
    gateway_id = architecture_manager.create_api_gateway(name, routes, rate_limiting)
    return {"gateway_id": gateway_id, "message": "Gateway created successfully"}

@app.get("/architecture/gateways")
async def list_gateways():
    """List all API gateways"""
    gateways = list(architecture_manager.gateways.values())
    return {"gateways": [gateway.dict() for gateway in gateways]}

# CQRS Endpoints
@app.post("/cqrs/commands/{command_type}")
async def execute_command(command_type: str, data: Dict[str, Any]):
    """Execute CQRS command"""
    try:
        result = await architecture_manager.execute_command(command_type, data)
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/cqrs/queries/{query_type}")
async def execute_query(query_type: str, parameters: Dict[str, Any]):
    """Execute CQRS query"""
    try:
        result = await architecture_manager.execute_query(query_type, parameters)
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

# Repository Pattern Endpoints
@app.post("/repository/users")
async def create_user_repository(user_data: Dict[str, Any]):
    """Create user using repository pattern"""
    uow = UnitOfWork()
    user_repo = uow.get_repository("users")
    
    user_id = user_repo.create(user_data)
    uow.commit()
    
    user = user_repo.get(user_id)
    return {"user_id": user_id, "user": user}

@app.get("/repository/users/{user_id}")
async def get_user_repository(user_id: str):
    """Get user using repository pattern"""
    uow = UnitOfWork()
    user_repo = uow.get_repository("users")
    
    user = user_repo.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

@app.get("/repository/users")
async def list_users_repository(limit: int = 100, offset: int = 0, status: str = None):
    """List users using repository pattern"""
    uow = UnitOfWork()
    user_repo = uow.get_repository("users")
    
    filters = {"status": status} if status else {}
    users = user_repo.list(filters, limit, offset)
    
    return {"users": users, "total": len(users)}

# Demo endpoints
@app.post("/demo/setup-microservices")
async def setup_microservices_demo():
    """Setup microservices architecture demo"""
    
    services = []
    
    # User service
    user_service_id = architecture_manager.register_service(
        name="User Service",
        version="1.0.0",
        pattern=ArchitecturePattern.MICROSERVICES,
        endpoints=["/users", "/auth"],
        dependencies=[]
    )
    services.append({"id": user_service_id, "name": "User Service"})
    
    # Order service
    order_service_id = architecture_manager.register_service(
        name="Order Service",
        version="1.0.0",
        pattern=ArchitecturePattern.MICROSERVICES,
        endpoints=["/orders", "/payments"],
        dependencies=[user_service_id]
    )
    services.append({"id": order_service_id, "name": "Order Service"})
    
    # Notification service
    notification_service_id = architecture_manager.register_service(
        name="Notification Service",
        version="1.0.0",
        pattern=ArchitecturePattern.MICROSERVICES,
        endpoints=["/notifications", "/emails"],
        dependencies=[user_service_id, order_service_id]
    )
    services.append({"id": notification_service_id, "name": "Notification Service"})
    
    # Create API gateway
    routes = [
        {"path": "/api/users/*", "service_id": user_service_id, "methods": ["GET", "POST"]},
        {"path": "/api/orders/*", "service_id": order_service_id, "methods": ["GET", "POST"]},
        {"path": "/api/notifications/*", "service_id": notification_service_id, "methods": ["GET", "POST"]}
    ]
    
    gateway_id = architecture_manager.create_api_gateway(
        name="Main API Gateway",
        routes=routes,
        rate_limiting={"requests_per_minute": 1000, "burst": 100}
    )
    
    return {
        "message": "Microservices architecture setup completed",
        "services": services,
        "gateway_id": gateway_id,
        "total_services": len(services)
    }

@app.post("/demo/test-cqrs-pattern")
async def test_cqrs_pattern():
    """Test CQRS pattern"""
    
    results = []
    
    # Test commands
    commands = [
        {"type": "CreateUser", "data": {"username": "john", "email": "john@example.com"}},
        {"type": "CreateUser", "data": {"username": "jane", "email": "jane@example.com"}},
        {"type": "UpdateUser", "data": {"user_id": "user_000001", "updates": {"status": "active"}}}
    ]
    
    for cmd in commands:
        result = await architecture_manager.execute_command(cmd["type"], cmd["data"])
        results.append({"type": "command", "action": cmd["type"], "result": result})
    
    # Test queries
    queries = [
        {"type": "GetUser", "parameters": {"user_id": "user_000001"}},
        {"type": "ListUsers", "parameters": {"limit": 10}}
    ]
    
    for query in queries:
        result = await architecture_manager.execute_query(query["type"], query["parameters"])
        results.append({"type": "query", "action": query["type"], "result": result})
    
    return {
        "message": "CQRS pattern test completed",
        "results": results,
        "commands_executed": len([r for r in results if r["type"] == "command"]),
        "queries_executed": len([r for r in results if r["type"] == "query"])
    }

@app.post("/demo/test-repository-pattern")
async def test_repository_pattern():
    """Test repository pattern"""
    
    # Create users using repository
    users_data = [
        {"username": "alice", "email": "alice@example.com", "status": "active"},
        {"username": "bob", "email": "bob@example.com", "status": "inactive"},
        {"username": "charlie", "email": "charlie@example.com", "status": "active"}
    ]
    
    created_users = []
    for user_data in users_data:
        result = await create_user_repository(user_data)
        created_users.append(result)
    
    # List users with filters
    active_users = await list_users_repository(status="active")
    
    return {
        "message": "Repository pattern test completed",
        "created_users": created_users,
        "active_users": active_users,
        "total_created": len(created_users),
        "total_active": len(active_users["users"])
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Architecture Patterns",
        "architecture_patterns": [p.value for p in ArchitecturePattern],
        "data_access_patterns": [p.value for p in DataAccessPattern],
        "caching_patterns": [p.value for p in CachingPattern],
        "endpoints": {
            "services": {
                "register": "POST /architecture/services",
                "list": "GET /architecture/services",
                "health": "GET /architecture/services/{service_id}/health"
            },
            "gateways": {
                "create": "POST /architecture/gateways",
                "list": "GET /architecture/gateways"
            },
            "cqrs": {
                "command": "POST /cqrs/commands/{command_type}",
                "query": "POST /cqrs/queries/{query_type}"
            },
            "repository": {
                "create_user": "POST /repository/users",
                "get_user": "GET /repository/users/{user_id}",
                "list_users": "GET /repository/users"
            }
        },
        "demo": {
            "microservices": "/demo/setup-microservices",
            "cqrs": "/demo/test-cqrs-pattern",
            "repository": "/demo/test-repository-pattern"
        },
        "features": [
            "Microservices architecture",
            "API Gateway pattern",
            "CQRS pattern",
            "Repository pattern",
            "Unit of Work pattern",
            "Event sourcing",
            "Circuit breaker pattern",
            "Service discovery",
            "Load balancing"
        ],
        "patterns_explained": {
            "microservices": "Decompose application into small, independent services",
            "api_gateway": "Single entry point for all microservices",
            "cqrs": "Separate read and write operations",
            "repository": "Abstract data access logic",
            "unit_of_work": "Manage transactions across multiple repositories",
            "event_sourcing": "Store all changes as events",
            "circuit_breaker": "Prevent cascading failures"
        },
        "architecture_benefits": {
            "scalability": "Independent scaling of services",
            "maintainability": "Clear separation of concerns",
            "resilience": "Failure isolation and recovery",
            "flexibility": "Easy to modify and extend"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
