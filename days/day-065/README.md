# Day 065 - Event-Driven Architecture Deep Dive

🎯 **Objective**
Master event-driven architecture patterns for building scalable, decoupled systems.

📚 **Concepts Covered**
- Event sourcing fundamentals
- CQRS implementation
- Event streaming
- Message brokers (RabbitMQ, Kafka)
- Eventual consistency
- Saga pattern

## Implementation

**Event Bus:**
```python
class EventBus:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.handlers = defaultdict(list)
        return cls._instance
    
    def subscribe(self, event_type: str, handler: callable):
        self.handlers[event_type].append(handler)
    
    async def publish(self, event_type: str, data: dict):
        handlers = self.handlers.get(event_type, [])
        await asyncio.gather(*[
            handler(data) for handler in handlers
        ], return_exceptions=True)

# Usage
event_bus = EventBus()

async def send_welcome_email(data):
    print(f"Sending email to {data['email']}")

event_bus.subscribe("user.created", send_welcome_email)
await event_bus.publish("user.created", {"email": "user@example.com"})
```

**Domain Events:**
```python
class DomainEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    event_type: str
    aggregate_id: str
    payload: dict

class OrderCreatedEvent(DomainEvent):
    event_type: str = "order.created"
    order_id: int
    user_id: int
    total_amount: Decimal
    items: List[dict]

# Publishing from service
class OrderService:
    async def create_order(self, data: OrderCreate):
        # Create order in DB
        order = await self.order_repo.create(data.dict())
        
        # Publish event
        event = OrderCreatedEvent(
            aggregate_id=str(order.id),
            order_id=order.id,
            user_id=order.user_id,
            total_amount=order.total_amount,
            items=[item.dict() for item in data.items]
        )
        
        await event_bus.publish("order.created", event.dict())
        
        return order
```

🔍 **Real-World Context**
Microservices communication, real-time analytics, audit trails, workflow automation, distributed systems
