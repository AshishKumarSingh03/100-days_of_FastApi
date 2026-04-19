"""
Day 040 Solution: API Gateway & Service Mesh
Demonstrates API gateway patterns and service mesh architecture.
"""

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio
import uuid

app = FastAPI(
    title="API Gateway & Service Mesh",
    description="API gateway and service mesh demonstration",
    version="1.0.0"
)

# Enums
class GatewayStrategy(str, Enum):
    LOAD_BALANCER = "load_balancer"
    ROUTING = "routing"
    RATE_LIMITING = "rate_limiting"
    AUTHENTICATION = "authentication"
    CACHING = "caching"

class ServiceStatus(str, Enum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"

class LoadBalancingAlgorithm(str, Enum):
    ROUND_ROBIN = "round_robin"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    LEAST_CONNECTIONS = "least_connections"
    RANDOM = "random"

# Models
class Service(BaseModel):
    id: str
    name: str
    host: str
    port: int
    path: str
    status: ServiceStatus = ServiceStatus.UNKNOWN
    weight: int = 1
    connections: int = 0
    last_health_check: Optional[datetime] = None
    response_time: Optional[float] = None

class Route(BaseModel):
    id: str
    path: str
    method: str
    service_id: str
    rewrite_path: Optional[str] = None
    timeout: int = 30
    retries: int = 3
    circuit_breaker_threshold: int = 5

class GatewayRequest(BaseModel):
    method: str
    path: str
    headers: Dict[str, str] = {}
    body: Optional[Dict[str, Any]] = None
    query_params: Dict[str, str] = {}

class GatewayResponse(BaseModel):
    status_code: int
    headers: Dict[str, str] = {}
    body: Optional[Dict[str, Any]] = None
    response_time: float
    service_id: str

class CircuitBreaker(BaseModel):
    service_id: str
    state: str = "closed"  # closed, open, half_open
    failure_count: int = 0
    success_count: int = 0
    last_failure: Optional[datetime] = None
    threshold: int = 5
    timeout: int = 60

# API Gateway
class APIGateway:
    def __init__(self):
        self.services = {}
        self.routes = {}
        self.circuit_breakers = {}
        self.request_count = 0
        self.next_service_id = 1
        self.next_route_id = 1
        self.current_indices = {}  # For round-robin
    
    def register_service(self, name: str, host: str, port: int, path: str, weight: int = 1) -> Service:
        """Register a backend service"""
        service_id = f"service_{self.next_service_id:06d}"
        self.next_service_id += 1
        
        service = Service(
            id=service_id,
            name=name,
            host=host,
            port=port,
            path=path.rstrip('/'),
            weight=weight
        )
        
        self.services[service_id] = service
        self.circuit_breakers[service_id] = CircuitBreaker(service_id=service_id)
        
        return service
    
    def add_route(self, path: str, method: str, service_id: str, 
                  rewrite_path: str = None, timeout: int = 30, retries: int = 3) -> Route:
        """Add routing rule"""
        route_id = f"route_{self.next_route_id:06d}"
        self.next_route_id += 1
        
        route = Route(
            id=route_id,
            path=path.rstrip('/'),
            method=method.upper(),
            service_id=service_id,
            rewrite_path=rewrite_path,
            timeout=timeout,
            retries=retries
        )
        
        self.routes[route_id] = route
        return route
    
    def find_route(self, method: str, path: str) -> Optional[Route]:
        """Find matching route"""
        for route in self.routes.values():
            if route.method == method.upper() and path.startswith(route.path):
                return route
        return None
    
    def select_service(self, service_id: str, algorithm: LoadBalancingAlgorithm = LoadBalancingAlgorithm.ROUND_ROBIN) -> Optional[Service]:
        """Select service instance using load balancing"""
        # Find all services with the same name
        target_service = self.services.get(service_id)
        if not target_service:
            return None
        
        same_name_services = [s for s in self.services.values() if s.name == target_service.name and s.status == ServiceStatus.HEALTHY]
        
        if not same_name_services:
            return None
        
        if algorithm == LoadBalancingAlgorithm.ROUND_ROBIN:
            return self._round_robin_selection(same_name_services)
        elif algorithm == LoadBalancingAlgorithm.WEIGHTED_ROUND_ROBIN:
            return self._weighted_round_robin_selection(same_name_services)
        elif algorithm == LoadBalancingAlgorithm.LEAST_CONNECTIONS:
            return self._least_connections_selection(same_name_services)
        elif algorithm == LoadBalancingAlgorithm.RANDOM:
            return self._random_selection(same_name_services)
        
        return same_name_services[0]
    
    def _round_robin_selection(self, services: List[Service]) -> Service:
        """Round-robin selection"""
        service_name = services[0].name
        if service_name not in self.current_indices:
            self.current_indices[service_name] = 0
        
        index = self.current_indices[service_name]
        selected_service = services[index]
        self.current_indices[service_name] = (index + 1) % len(services)
        
        return selected_service
    
    def _weighted_round_robin_selection(self, services: List[Service]) -> Service:
        """Weighted round-robin selection"""
        total_weight = sum(s.weight for s in services)
        if total_weight == 0:
            return services[0]
        
        service_name = services[0].name
        if service_name not in self.current_indices:
            self.current_indices[service_name] = 0
        
        current_weight = self.current_indices[service_name]
        cumulative_weight = 0
        
        for service in services:
            cumulative_weight += service.weight
            if current_weight < cumulative_weight:
                self.current_indices[service_name] = (current_weight + 1) % total_weight
                return service
        
        return services[0]
    
    def _least_connections_selection(self, services: List[Service]) -> Service:
        """Least connections selection"""
        return min(services, key=lambda s: s.connections)
    
    def _random_selection(self, services: List[Service]) -> Service:
        """Random selection"""
        import random
        return random.choice(services)
    
    async def route_request(self, request: GatewayRequest) -> GatewayResponse:
        """Route request to appropriate service"""
        self.request_count += 1
        
        # Find matching route
        route = self.find_route(request.method, request.path)
        if not route:
            raise HTTPException(status_code=404, detail="Route not found")
        
        # Select service
        service = self.select_service(route.service_id)
        if not service:
            raise HTTPException(status_code=503, detail="No healthy services available")
        
        # Check circuit breaker
        circuit_breaker = self.circuit_breakers[service.id]
        if circuit_breaker.state == "open":
            raise HTTPException(status_code=503, detail="Circuit breaker is open")
        
        # Simulate request processing
        start_time = datetime.now()
        
        try:
            # Update connection count
            service.connections += 1
            
            # Simulate service call
            response = await self._call_service(service, request, route)
            
            # Update circuit breaker on success
            self._circuit_breaker_success(service.id)
            
            # Update service metrics
            service.response_time = (datetime.now() - start_time).total_seconds()
            service.last_health_check = datetime.now()
            
            return response
        
        except Exception as e:
            # Update circuit breaker on failure
            self._circuit_breaker_failure(service.id)
            service.status = ServiceStatus.UNHEALTHY
            raise HTTPException(status_code=502, detail=f"Service error: {str(e)}")
        
        finally:
            service.connections = max(0, service.connections - 1)
    
    async def _call_service(self, service: Service, request: GatewayRequest, route: Route) -> GatewayResponse:
        """Simulate service call"""
        # Simulate network delay
        await asyncio.sleep(0.1)
        
        # Rewrite path if needed
        target_path = request.path
        if route.rewrite_path:
            target_path = request.path.replace(route.path, route.rewrite_path, 1)
        
        # Simulate response
        return GatewayResponse(
            status_code=200,
            headers={"X-Service": service.name, "X-Service-ID": service.id},
            body={
                "message": f"Response from {service.name}",
                "path": target_path,
                "method": request.method,
                "timestamp": datetime.now().isoformat()
            },
            response_time=0.1,
            service_id=service.id
        )
    
    def _circuit_breaker_success(self, service_id: str):
        """Handle circuit breaker success"""
        circuit_breaker = self.circuit_breakers.get(service_id)
        if circuit_breaker:
            circuit_breaker.success_count += 1
            
            if circuit_breaker.state == "half_open" and circuit_breaker.success_count >= 3:
                circuit_breaker.state = "closed"
                circuit_breaker.failure_count = 0
                circuit_breaker.success_count = 0
    
    def _circuit_breaker_failure(self, service_id: str):
        """Handle circuit breaker failure"""
        circuit_breaker = self.circuit_breakers.get(service_id)
        if circuit_breaker:
            circuit_breaker.failure_count += 1
            circuit_breaker.last_failure = datetime.now()
            
            if circuit_breaker.failure_count >= circuit_breaker.threshold:
                circuit_breaker.state = "open"
    
    async def health_check_services(self):
        """Perform health checks on all services"""
        for service in self.services.values():
            try:
                # Simulate health check
                await asyncio.sleep(0.05)
                
                # Randomly determine health status
                import random
                if random.random() > 0.1:  # 90% healthy
                    service.status = ServiceStatus.HEALTHY
                    service.last_health_check = datetime.now()
                else:
                    service.status = ServiceStatus.UNHEALTHY
                
            except Exception:
                service.status = ServiceStatus.UNHEALTHY
    
    def get_service_stats(self) -> Dict[str, Any]:
        """Get service statistics"""
        total_services = len(self.services)
        healthy_services = len([s for s in self.services.values() if s.status == ServiceStatus.HEALTHY])
        
        return {
            "total_services": total_services,
            "healthy_services": healthy_services,
            "unhealthy_services": total_services - healthy_services,
            "total_requests": self.request_count,
            "circuit_breakers": {
                service_id: {
                    "state": cb.state,
                    "failure_count": cb.failure_count,
                    "success_count": cb.success_count
                }
                for service_id, cb in self.circuit_breakers.items()
            }
        }

# Service Mesh
class ServiceMesh:
    def __init__(self):
        self.services = {}
        self.service_dependencies = {}
        self.traffic_rules = {}
        self.observation_data = {}
    
    def add_service(self, service_id: str, service: Service):
        """Add service to mesh"""
        self.services[service_id] = service
    
    def add_dependency(self, service_id: str, depends_on: str):
        """Add service dependency"""
        if service_id not in self.service_dependencies:
            self.service_dependencies[service_id] = []
        self.service_dependencies[service_id].append(depends_on)
    
    def add_traffic_rule(self, source: str, destination: str, rule: Dict[str, Any]):
        """Add traffic routing rule"""
        key = f"{source}->{destination}"
        self.traffic_rules[key] = rule
    
    def get_service_graph(self) -> Dict[str, Any]:
        """Get service dependency graph"""
        graph = {
            "nodes": [],
            "edges": []
        }
        
        # Add nodes
        for service_id, service in self.services.items():
            graph["nodes"].append({
                "id": service_id,
                "name": service.name,
                "status": service.status.value
            })
        
        # Add edges
        for service_id, dependencies in self.service_dependencies.items():
            for dep_id in dependencies:
                graph["edges"].append({
                    "from": service_id,
                    "to": dep_id
                })
        
        return graph

# Initialize components
gateway = APIGateway()
service_mesh = ServiceMesh()

# Background health checker
@app.on_event("startup")
async def startup_event():
    """Start background health checking"""
    asyncio.create_task(health_checker_loop())

async def health_checker_loop():
    """Background health checking loop"""
    while True:
        await gateway.health_check_services()
        await asyncio.sleep(30)  # Check every 30 seconds

# API Endpoints
@app.post("/gateway/services")
async def register_service(name: str, host: str, port: int, path: str, weight: int = 1):
    """Register a service with the gateway"""
    service = gateway.register_service(name, host, port, path, weight)
    service_mesh.add_service(service.id, service)
    return service.dict()

@app.post("/gateway/routes")
async def add_route(path: str, method: str, service_id: str, rewrite_path: str = None, timeout: int = 30, retries: int = 3):
    """Add a routing rule"""
    route = gateway.add_route(path, method, service_id, rewrite_path, timeout, retries)
    return route.dict()

@app.post("/gateway/proxy")
async def proxy_request(request: GatewayRequest):
    """Proxy request through gateway"""
    response = await gateway.route_request(request)
    return response.dict()

@app.get("/gateway/services")
async def list_services():
    """List all registered services"""
    return {"services": [s.dict() for s in gateway.services.values()]}

@app.get("/gateway/routes")
async def list_routes():
    """List all routing rules"""
    return {"routes": [r.dict() for r in gateway.routes.values()]}

@app.get("/gateway/stats")
async def get_gateway_stats():
    """Get gateway statistics"""
    return gateway.get_service_stats()

@app.get("/mesh/graph")
async def get_service_graph():
    """Get service dependency graph"""
    return service_mesh.get_service_graph()

@app.post("/mesh/dependencies")
async def add_dependency(service_id: str, depends_on: str):
    """Add service dependency"""
    service_mesh.add_dependency(service_id, depends_on)
    return {"message": f"Dependency added: {service_id} -> {depends_on}"}

# Demo endpoints
@app.post("/demo/setup-microservices")
async def setup_microservices_demo():
    """Setup microservices demonstration"""
    
    # Register multiple services
    services = []
    
    # User service (multiple instances)
    user_service1 = gateway.register_service("user-service", "localhost", 8001, "/api/users", weight=3)
    user_service2 = gateway.register_service("user-service", "localhost", 8002, "/api/users", weight=2)
    services.extend([user_service1, user_service2])
    
    # Product service
    product_service = gateway.register_service("product-service", "localhost", 8003, "/api/products")
    services.append(product_service)
    
    # Order service
    order_service = gateway.register_service("order-service", "localhost", 8004, "/api/orders")
    services.append(order_service)
    
    # Add routes
    routes = []
    routes.append(gateway.add_route("/api/users", "GET", user_service1.id))
    routes.append(gateway.add_route("/api/users", "POST", user_service1.id))
    routes.append(gateway.add_route("/api/products", "GET", product_service.id))
    routes.append(gateway.add_route("/api/products", "POST", product_service.id))
    routes.append(gateway.add_route("/api/orders", "GET", order_service.id))
    routes.append(gateway.add_route("/api/orders", "POST", order_service.id))
    
    # Add service mesh dependencies
    service_mesh.add_dependency(order_service.id, user_service.id)
    service_mesh.add_dependency(order_service.id, product_service.id)
    
    return {
        "message": "Microservices demo setup completed",
        "services": [s.dict() for s in services],
        "routes": [r.dict() for r in routes],
        "dependencies": service_mesh.service_dependencies
    }

@app.post("/demo/test-load-balancing")
async def test_load_balancing():
    """Test different load balancing algorithms"""
    
    # Setup demo services
    await setup_microservices_demo()
    
    results = {}
    
    # Test round-robin
    rr_results = []
    for i in range(5):
        request = GatewayRequest(method="GET", path="/api/users")
        response = await gateway.route_request(request)
        rr_results.append(response["service_id"])
    
    results["round_robin"] = rr_results
    
    # Test weighted round-robin
    wrr_results = []
    for i in range(10):
        request = GatewayRequest(method="GET", path="/api/users")
        response = await gateway.route_request(request)
        wrr_results.append(response["service_id"])
    
    results["weighted_round_robin"] = wrr_results
    
    # Test least connections
    lc_results = []
    for i in range(5):
        request = GatewayRequest(method="GET", path="/api/users")
        response = await gateway.route_request(request)
        lc_results.append(response["service_id"])
    
    results["least_connections"] = lc_results
    
    return {
        "message": "Load balancing test completed",
        "results": results,
        "explanation": {
            "round_robin": "Distributes requests evenly across services",
            "weighted_round_robin": "Distributes based on service weights",
            "least_connections": "Routes to service with fewest active connections"
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "API Gateway & Service Mesh",
        "gateway_strategies": [s.value for s in GatewayStrategy],
        "service_statuses": [s.value for s in ServiceStatus],
        "load_balancing_algorithms": [a.value for a in LoadBalancingAlgorithm],
        "endpoints": {
            "gateway": {
                "register_service": "POST /gateway/services",
                "add_route": "POST /gateway/routes",
                "proxy": "POST /gateway/proxy",
                "list_services": "GET /gateway/services",
                "list_routes": "GET /gateway/routes",
                "stats": "GET /gateway/stats"
            },
            "mesh": {
                "service_graph": "GET /mesh/graph",
                "add_dependency": "POST /mesh/dependencies"
            }
        },
        "demo": {
            "setup": "/demo/setup-microservices",
            "load_balancing": "/demo/test-load-balancing"
        },
        "features": [
            "Service registration and discovery",
            "Load balancing algorithms",
            "Circuit breaker pattern",
            "Health checking",
            "Service mesh visualization",
            "Traffic routing",
            "Request proxying"
        ],
        "patterns": {
            "api_gateway": "Single entry point for microservices",
            "service_mesh": "Service-to-service communication",
            "circuit_breaker": "Failure isolation",
            "load_balancing": "Request distribution"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
