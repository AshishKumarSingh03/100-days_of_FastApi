"""
Day 028 Solution: Microservices Architecture & Service Communication
Demonstrates microservices patterns and inter-service communication.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio
import uuid
import json

app = FastAPI(
    title="Microservices Architecture & Service Communication",
    description="Multi-service architecture with communication patterns",
    version="1.0.0"
)

# Enums
class ServiceType(str, Enum):
    USER_SERVICE = "user_service"
    ORDER_SERVICE = "order_service"
    PRODUCT_SERVICE = "product_service"
    NOTIFICATION_SERVICE = "notification_service"
    PAYMENT_SERVICE = "payment_service"

class CommunicationPattern(str, Enum):
    SYNC = "synchronous"
    ASYNC = "asynchronous"
    EVENT_DRIVEN = "event_driven"
    REQUEST_REPLY = "request_reply"

# Models
class ServiceInfo(BaseModel):
    name: str
    type: ServiceType
    version: str
    health_status: str
    last_heartbeat: datetime

class ServiceMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_service: str
    target_service: str
    message_type: str
    payload: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)
    correlation_id: Optional[str] = None

class ServiceEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str
    source_service: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)
    version: str = "1.0"

class APIGatewayRequest(BaseModel):
    path: str
    method: str
    headers: Dict[str, str] = {}
    body: Optional[Dict[str, Any]] = None
    user_id: Optional[str] = None

# Service Registry
class ServiceRegistry:
    def __init__(self):
        self.services = {}
        self.health_checks = {}
    
    def register_service(self, service_info: ServiceInfo):
        """Register a new service"""
        self.services[service_info.name] = service_info
        self.health_checks[service_info.name] = asyncio.create_task(
            self._health_check_loop(service_info.name)
        )
    
    def unregister_service(self, service_name: str):
        """Unregister a service"""
        if service_name in self.services:
            del self.services[service_name]
        
        if service_name in self.health_checks:
            self.health_checks[service_name].cancel()
            del self.health_checks[service_name]
    
    def get_service(self, service_name: str) -> Optional[ServiceInfo]:
        """Get service information"""
        return self.services.get(service_name)
    
    def list_services(self) -> List[ServiceInfo]:
        """List all registered services"""
        return list(self.services.values())
    
    async def _health_check_loop(self, service_name: str):
        """Background health check for service"""
        while service_name in self.services:
            await asyncio.sleep(30)  # Check every 30 seconds
            
            if service_name in self.services:
                # Update health status (mock implementation)
                service = self.services[service_name]
                service.last_heartbeat = datetime.now()
                service.health_status = "healthy"

# Message Broker
class MessageBroker:
    def __init__(self):
        self.subscribers = {}  # event_type -> [services]
        self.message_queue = asyncio.Queue()
        self.event_history = []
    
    def subscribe(self, service_name: str, event_types: List[str]):
        """Subscribe service to event types"""
        for event_type in event_types:
            if event_type not in self.subscribers:
                self.subscribers[event_type] = []
            
            if service_name not in self.subscribers[event_type]:
                self.subscribers[event_type].append(service_name)
    
    def unsubscribe(self, service_name: str, event_types: List[str]):
        """Unsubscribe service from event types"""
        for event_type in event_types:
            if event_type in self.subscribers:
                if service_name in self.subscribers[event_type]:
                    self.subscribers[event_type].remove(service_name)
    
    async def publish_event(self, event: ServiceEvent):
        """Publish event to subscribers"""
        self.event_history.append(event)
        
        # Keep only last 1000 events
        if len(self.event_history) > 1000:
            self.event_history = self.event_history[-1000:]
        
        # Notify subscribers
        if event.event_type in self.subscribers:
            for service_name in self.subscribers[event.event_type]:
                await self.message_queue.put({
                    "type": "event",
                    "event": event,
                    "target_service": service_name
                })
    
    async def send_message(self, message: ServiceMessage):
        """Send direct message to service"""
        await self.message_queue.put({
            "type": "message",
            "message": message,
            "target_service": message.target_service
        })
    
    async def get_messages_for_service(self, service_name: str) -> List[Dict]:
        """Get messages for a specific service"""
        messages = []
        
        # Check queue for messages
        while not self.message_queue.empty():
            try:
                item = self.message_queue.get_nowait()
                if item["target_service"] == service_name:
                    messages.append(item)
            except asyncio.QueueEmpty:
                break
        
        return messages

# API Gateway
class APIGateway:
    def __init__(self, service_registry: ServiceRegistry, message_broker: MessageBroker):
        self.service_registry = service_registry
        self.message_broker = message_broker
        self.routes = {}
    
    def add_route(self, path: str, service_name: str):
        """Add route to service"""
        self.routes[path] = service_name
    
    async def route_request(self, request: APIGatewayRequest) -> Dict[str, Any]:
        """Route request to appropriate service"""
        # Find target service
        target_service = None
        
        for path_pattern, service_name in self.routes.items():
            if request.path.startswith(path_pattern):
                target_service = service_name
                break
        
        if not target_service:
            raise HTTPException(status_code=404, detail="Service not found for path")
        
        # Check service health
        service = self.service_registry.get_service(target_service)
        if not service or service.health_status != "healthy":
            raise HTTPException(status_code=503, detail=f"Service {target_service} unavailable")
        
        # Forward request to service
        message = ServiceMessage(
            source_service="api_gateway",
            target_service=target_service,
            message_type="http_request",
            payload={
                "path": request.path,
                "method": request.method,
                "headers": request.headers,
                "body": request.body,
                "user_id": request.user_id
            }
        )
        
        await self.message_broker.send_message(message)
        
        return {
            "message": "Request routed to service",
            "target_service": target_service,
            "request_id": message.id
        }

# Mock Microservices
class UserService:
    def __init__(self, message_broker: MessageBroker):
        self.message_broker = message_broker
        self.users = {}
        self.next_id = 1
    
    async def create_user(self, username: str, email: str) -> Dict[str, Any]:
        """Create new user"""
        user_id = f"user_{self.next_id:06d}"
        self.next_id += 1
        
        user = {
            "id": user_id,
            "username": username,
            "email": email,
            "created_at": datetime.now().isoformat()
        }
        
        self.users[user_id] = user
        
        # Publish user created event
        event = ServiceEvent(
            event_type="user_created",
            source_service="user_service",
            data=user
        )
        await self.message_broker.publish_event(event)
        
        return user
    
    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        return self.users.get(user_id)
    
    async def handle_message(self, message: ServiceMessage) -> Dict[str, Any]:
        """Handle incoming message"""
        if message.message_type == "http_request":
            payload = message.payload
            
            if payload["method"] == "POST" and payload["path"].endswith("/users"):
                body = payload.get("body", {})
                return await self.create_user(
                    body.get("username", "unknown"),
                    body.get("email", "unknown@example.com")
                )
            
            elif payload["method"] == "GET" and "/users/" in payload["path"]:
                user_id = payload["path"].split("/")[-1]
                user = await self.get_user(user_id)
                if user:
                    return user
                else:
                    raise HTTPException(status_code=404, detail="User not found")
        
        return {"error": "Unsupported message type"}

class OrderService:
    def __init__(self, message_broker: MessageBroker):
        self.message_broker = message_broker
        self.orders = {}
        self.next_id = 1
    
    async def create_order(self, user_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create new order"""
        order_id = f"order_{self.next_id:06d}"
        self.next_id += 1
        
        total_amount = sum(item.get("price", 0) * item.get("quantity", 1) for item in items)
        
        order = {
            "id": order_id,
            "user_id": user_id,
            "items": items,
            "total_amount": total_amount,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        self.orders[order_id] = order
        
        # Publish order created event
        event = ServiceEvent(
            event_type="order_created",
            source_service="order_service",
            data=order
        )
        await self.message_broker.publish_event(event)
        
        return order
    
    async def handle_message(self, message: ServiceMessage) -> Dict[str, Any]:
        """Handle incoming message"""
        if message.message_type == "http_request":
            payload = message.payload
            
            if payload["method"] == "POST" and payload["path"].endswith("/orders"):
                body = payload.get("body", {})
                return await self.create_order(
                    body.get("user_id", "unknown"),
                    body.get("items", [])
                )
        
        return {"error": "Unsupported message type"}

class NotificationService:
    def __init__(self, message_broker: MessageBroker):
        self.message_broker = message_broker
        self.notifications = []
    
    async def send_notification(self, user_id: str, message: str, notification_type: str = "info") -> Dict[str, Any]:
        """Send notification to user"""
        notification = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "message": message,
            "type": notification_type,
            "created_at": datetime.now().isoformat()
        }
        
        self.notifications.append(notification)
        
        # Keep only last 100 notifications
        if len(self.notifications) > 100:
            self.notifications = self.notifications[-100:]
        
        return notification
    
    async def handle_event(self, event: ServiceEvent):
        """Handle events from other services"""
        if event.event_type == "user_created":
            await self.send_notification(
                event.data["id"],
                f"Welcome {event.data['username']}! Your account has been created.",
                "welcome"
            )
        
        elif event.event_type == "order_created":
            await self.send_notification(
                event.data["user_id"],
                f"Your order {event.data['id']} has been created. Total: ${event.data['total_amount']}",
                "order"
            )

# Initialize components
service_registry = ServiceRegistry()
message_broker = MessageBroker()
api_gateway = APIGateway(service_registry, message_broker)

# Create and register services
user_service = UserService(message_broker)
order_service = OrderService(message_broker)
notification_service = NotificationService(message_broker)

# Register services
service_registry.register_service(ServiceInfo(
    name="user_service",
    type=ServiceType.USER_SERVICE,
    version="1.0.0",
    health_status="healthy",
    last_heartbeat=datetime.now()
))

service_registry.register_service(ServiceInfo(
    name="order_service",
    type=ServiceType.ORDER_SERVICE,
    version="1.0.0",
    health_status="healthy",
    last_heartbeat=datetime.now()
))

service_registry.register_service(ServiceInfo(
    name="notification_service",
    type=ServiceType.NOTIFICATION_SERVICE,
    version="1.0.0",
    health_status="healthy",
    last_heartbeat=datetime.now()
))

# Setup event subscriptions
message_broker.subscribe("notification_service", ["user_created", "order_created"])

# Setup API Gateway routes
api_gateway.add_route("/users", "user_service")
api_gateway.add_route("/orders", "order_service")

# API Endpoints
@app.post("/gateway/request")
async def gateway_request(request: APIGatewayRequest):
    """Route request through API Gateway"""
    try:
        result = await api_gateway.route_request(request)
        return result
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/services")
async def list_services():
    """List all registered services"""
    services = service_registry.list_services()
    return {"services": [service.dict() for service in services]}

@app.get("/services/{service_name}")
async def get_service(service_name: str):
    """Get specific service information"""
    service = service_registry.get_service(service_name)
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    return service.dict()

@app.post("/events")
async def publish_event(event: ServiceEvent):
    """Publish event to message broker"""
    await message_broker.publish_event(event)
    return {"message": "Event published", "event_id": event.event_id}

@app.get("/events")
async def get_events(limit: int = 50):
    """Get recent events"""
    events = message_broker.event_history[-limit:]
    return {"events": [event.dict() for event in events]}

@app.get("/services/{service_name}/messages")
async def get_service_messages(service_name: str):
    """Get messages for a service"""
    messages = await message_broker.get_messages_for_service(service_name)
    return {"messages": messages}

# Demo endpoints
@app.post("/demo/create-user-and-order")
async def create_user_and_order():
    """Demo: Create user and order to show service communication"""
    
    # Create user through service
    user = await user_service.create_user("demo_user", "demo@example.com")
    
    # Wait a bit for event processing
    await asyncio.sleep(0.1)
    
    # Create order through service
    order = await order_service.create_order(
        user["id"],
        [
            {"name": "Product 1", "price": 29.99, "quantity": 2},
            {"name": "Product 2", "price": 49.99, "quantity": 1}
        ]
    )
    
    # Wait for event processing
    await asyncio.sleep(0.1)
    
    return {
        "user": user,
        "order": order,
        "notifications": notification_service.notifications[-2:],  # Last 2 notifications
        "events": message_broker.event_history[-2:]  # Last 2 events
    }

@app.post("/demo/gateway-flow")
async def demo_gateway_flow():
    """Demo: Request flow through API Gateway"""
    
    # Create user through gateway
    user_request = APIGatewayRequest(
        path="/users",
        method="POST",
        body={"username": "gateway_user", "email": "gateway@example.com"}
    )
    
    user_result = await api_gateway.route_request(user_request)
    
    # Create order through gateway
    order_request = APIGatewayRequest(
        path="/orders",
        method="POST",
        body={"user_id": "demo_user", "items": [{"name": "Demo Product", "price": 19.99, "quantity": 1}]}
    )
    
    order_result = await api_gateway.route_request(order_request)
    
    return {
        "user_request_result": user_result,
        "order_request_result": order_result,
        "message": "Requests routed through API Gateway successfully"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Microservices Architecture & Service Communication",
        "services": [s.value for s in ServiceType],
        "communication_patterns": [p.value for p in CommunicationPattern],
        "endpoints": {
            "gateway": "/gateway/request",
            "services": "/services",
            "events": "/events",
            "service_messages": "/services/{service_name}/messages"
        },
        "demo": {
            "user_order_flow": "/demo/create-user-and-order",
            "gateway_flow": "/demo/gateway-flow"
        },
        "components": {
            "service_registry": "Service discovery and health monitoring",
            "message_broker": "Event-driven communication",
            "api_gateway": "Request routing and load balancing",
            "microservices": "Domain-specific services"
        },
        "features": [
            "Service registration and discovery",
            "Health monitoring",
            "Event-driven architecture",
            "API Gateway pattern",
            "Message queuing"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
