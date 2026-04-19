"""
Day 041 Solution: Event-Driven Architecture & Message Queues
Demonstrates event-driven patterns and message queue implementations.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio
import uuid

app = FastAPI(
    title="Event-Driven Architecture & Message Queues",
    description="Event-driven architecture and message queue demonstration",
    version="1.0.0"
)

# Enums
class EventType(str, Enum):
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    ORDER_CREATED = "order_created"
    ORDER_UPDATED = "order_updated"
    PAYMENT_PROCESSED = "payment_processed"
    PRODUCT_UPDATED = "product_updated"
    NOTIFICATION_SENT = "notification_sent"

class MessagePriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"

class QueueType(str, Enum):
    FIFO = "fifo"
    PRIORITY = "priority"
    DEAD_LETTER = "dead_letter"
    DELAYED = "delayed"

# Models
class Event(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: EventType
    aggregate_id: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)
    version: int = 1
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None

class Message(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    queue_name: str
    payload: Dict[str, Any]
    priority: MessagePriority = MessagePriority.NORMAL
    created_at: datetime = Field(default_factory=datetime.now)
    retry_count: int = 0
    max_retries: int = 3
    delay_until: Optional[datetime] = None
    expires_at: Optional[datetime] = None

class Subscription(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: EventType
    subscriber_id: str
    endpoint: str
    filter_criteria: Optional[Dict[str, Any]] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class Queue(BaseModel):
    name: str
    queue_type: QueueType
    max_size: Optional[int] = None
    message_ttl: Optional[int] = None
    dead_letter_queue: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)

# Event Store
class EventStore:
    def __init__(self):
        self.events = []
        self.snapshots = {}
        self.next_event_id = 1
    
    def append_event(self, event: Event) -> Event:
        """Append event to event store"""
        self.events.append(event)
        return event
    
    def get_events_for_aggregate(self, aggregate_id: str, from_version: int = 0) -> List[Event]:
        """Get events for specific aggregate"""
        return [e for e in self.events if e.aggregate_id == aggregate_id and e.version > from_version]
    
    def get_events_by_type(self, event_type: EventType) -> List[Event]:
        """Get events by type"""
        return [e for e in self.events if e.event_type == event_type]
    
    def create_snapshot(self, aggregate_id: str, data: Dict[str, Any], version: int):
        """Create aggregate snapshot"""
        self.snapshots[aggregate_id] = {
            "data": data,
            "version": version,
            "created_at": datetime.now()
        }
    
    def get_snapshot(self, aggregate_id: str) -> Optional[Dict[str, Any]]:
        """Get aggregate snapshot"""
        return self.snapshots.get(aggregate_id)

# Message Queue
class MessageQueue:
    def __init__(self, name: str, queue_type: QueueType = QueueType.FIFO):
        self.name = name
        self.queue_type = queue_type
        self.messages = []
        self.consumers = []
        self.dead_letter_queue = None
    
    async def enqueue(self, message: Message) -> bool:
        """Add message to queue"""
        if self.queue_type == QueueType.PRIORITY:
            self._enqueue_priority(message)
        elif self.queue_type == QueueType.DELAYED:
            self._enqueue_delayed(message)
        else:
            self.messages.append(message)
        
        return True
    
    def _enqueue_priority(self, message: Message):
        """Enqueue with priority ordering"""
        priority_order = {MessagePriority.CRITICAL: 0, MessagePriority.HIGH: 1, 
                         MessagePriority.NORMAL: 2, MessagePriority.LOW: 3}
        
        insert_index = 0
        for i, msg in enumerate(self.messages):
            if priority_order[message.priority] <= priority_order[msg.priority]:
                insert_index = i
                break
            insert_index = i + 1
        
        self.messages.insert(insert_index, message)
    
    def _enqueue_delayed(self, message: Message):
        """Enqueue with delay"""
        if message.delay_until and message.delay_until > datetime.now():
            # Schedule for later (in real implementation, use a scheduler)
            asyncio.create_task(self._schedule_delayed_message(message))
        else:
            self.messages.append(message)
    
    async def _schedule_delayed_message(self, message: Message):
        """Schedule delayed message"""
        if message.delay_until:
            delay = (message.delay_until - datetime.now()).total_seconds()
            if delay > 0:
                await asyncio.sleep(delay)
                self.messages.append(message)
    
    async def dequeue(self) -> Optional[Message]:
        """Remove message from queue"""
        if not self.messages:
            return None
        
        # Check for delayed messages
        if self.queue_type == QueueType.DELAYED:
            now = datetime.now()
            ready_messages = [m for m in self.messages 
                            if not m.delay_until or m.delay_until <= now]
            if not ready_messages:
                return None
        
        message = self.messages.pop(0)
        
        # Check expiration
        if message.expires_at and message.expires_at < datetime.now():
            return await self.dequeue()  # Try next message
        
        return message
    
    def peek(self) -> Optional[Message]:
        """Peek at next message without removing"""
        return self.messages[0] if self.messages else None
    
    def size(self) -> int:
        """Get queue size"""
        return len(self.messages)
    
    def clear(self):
        """Clear queue"""
        self.messages.clear()

# Event Bus
class EventBus:
    def __init__(self):
        self.subscriptions = {}
        self.message_queues = {}
        self.event_store = EventStore()
        self.next_queue_id = 1
    
    def subscribe(self, event_type: EventType, subscriber_id: str, endpoint: str, 
                 filter_criteria: Dict[str, Any] = None) -> Subscription:
        """Subscribe to event type"""
        if event_type not in self.subscriptions:
            self.subscriptions[event_type] = []
        
        subscription = Subscription(
            event_type=event_type,
            subscriber_id=subscriber_id,
            endpoint=endpoint,
            filter_criteria=filter_criteria
        )
        
        self.subscriptions[event_type].append(subscription)
        return subscription
    
    def unsubscribe(self, subscription_id: str):
        """Unsubscribe from event"""
        for event_type, subs in self.subscriptions.items():
            self.subscriptions[event_type] = [s for s in subs if s.id != subscription_id]
    
    async def publish(self, event: Event) -> List[bool]:
        """Publish event to subscribers"""
        # Store event
        self.event_store.append_event(event)
        
        # Find matching subscriptions
        subscriptions = self.subscriptions.get(event.event_type, [])
        results = []
        
        for subscription in subscriptions:
            if not subscription.is_active:
                continue
            
            # Apply filter criteria
            if subscription.filter_criteria:
                if not self._matches_filter(event.data, subscription.filter_criteria):
                    continue
            
            # Send to subscriber
            try:
                success = await self._send_to_subscriber(subscription, event)
                results.append(success)
            except Exception as e:
                results.append(False)
        
        return results
    
    def _matches_filter(self, event_data: Dict[str, Any], filter_criteria: Dict[str, Any]) -> bool:
        """Check if event data matches filter criteria"""
        for key, value in filter_criteria.items():
            if key not in event_data or event_data[key] != value:
                return False
        return True
    
    async def _send_to_subscriber(self, subscription: Subscription, event: Event) -> bool:
        """Send event to subscriber endpoint"""
        # In real implementation, make HTTP request to endpoint
        # For demo, simulate success
        await asyncio.sleep(0.01)
        return True
    
    def create_queue(self, name: str, queue_type: QueueType = QueueType.FIFO) -> MessageQueue:
        """Create message queue"""
        queue = MessageQueue(name, queue_type)
        self.message_queues[name] = queue
        return queue
    
    def get_queue(self, name: str) -> Optional[MessageQueue]:
        """Get message queue by name"""
        return self.message_queues.get(name)
    
    def list_queues(self) -> List[str]:
        """List all queue names"""
        return list(self.message_queues.keys())

# Event Sourcing Aggregate
class UserAggregate:
    def __init__(self, user_id: str):
        self.id = user_id
        self.username = None
        self.email = None
        self.is_active = False
        self.version = 0
        self.uncommitted_events = []
    
    def create_user(self, username: str, email: str):
        """Create user event"""
        event = Event(
            event_type=EventType.USER_CREATED,
            aggregate_id=self.id,
            data={"username": username, "email": email},
            version=self.version + 1
        )
        self.uncommitted_events.append(event)
        self._apply_event(event)
    
    def update_email(self, new_email: str):
        """Update email event"""
        event = Event(
            event_type=EventType.USER_UPDATED,
            aggregate_id=self.id,
            data={"email": new_email},
            version=self.version + 1
        )
        self.uncommitted_events.append(event)
        self._apply_event(event)
    
    def delete_user(self):
        """Delete user event"""
        event = Event(
            event_type=EventType.USER_DELETED,
            aggregate_id=self.id,
            data={},
            version=self.version + 1
        )
        self.uncommitted_events.append(event)
        self._apply_event(event)
    
    def _apply_event(self, event: Event):
        """Apply event to aggregate state"""
        if event.event_type == EventType.USER_CREATED:
            self.username = event.data["username"]
            self.email = event.data["email"]
            self.is_active = True
        elif event.event_type == EventType.USER_UPDATED:
            if "email" in event.data:
                self.email = event.data["email"]
        elif event.event_type == EventType.USER_DELETED:
            self.is_active = False
        
        self.version = event.version
    
    def get_uncommitted_events(self) -> List[Event]:
        """Get uncommitted events"""
        return self.uncommitted_events.copy()
    
    def mark_events_committed(self):
        """Mark events as committed"""
        self.uncommitted_events.clear()

# Initialize event bus
event_bus = EventBus()

# API Endpoints
@app.post("/events/publish")
async def publish_event(event_type: EventType, aggregate_id: str, data: Dict[str, Any]):
    """Publish event to event bus"""
    event = Event(
        event_type=event_type,
        aggregate_id=aggregate_id,
        data=data
    )
    
    results = await event_bus.publish(event)
    
    return {
        "event_id": event.id,
        "published": True,
        "subscriber_results": results,
        "total_subscribers": len(results)
    }

@app.post("/events/subscribe")
async def subscribe_to_events(event_type: EventType, subscriber_id: str, endpoint: str, 
                             filter_criteria: Dict[str, Any] = None):
    """Subscribe to event type"""
    subscription = event_bus.subscribe(event_type, subscriber_id, endpoint, filter_criteria)
    return subscription.dict()

@app.delete("/events/unsubscribe/{subscription_id}")
async def unsubscribe_from_events(subscription_id: str):
    """Unsubscribe from events"""
    event_bus.unsubscribe(subscription_id)
    return {"message": f"Unsubscribed from subscription {subscription_id}"}

@app.get("/events/aggregate/{aggregate_id}")
async def get_aggregate_events(aggregate_id: str, from_version: int = 0):
    """Get events for aggregate"""
    events = event_bus.event_store.get_events_for_aggregate(aggregate_id, from_version)
    return {"events": [e.dict() for e in events], "count": len(events)}

@app.get("/events/type/{event_type}")
async def get_events_by_type(event_type: EventType):
    """Get events by type"""
    events = event_bus.event_store.get_events_by_type(event_type)
    return {"events": [e.dict() for e in events], "count": len(events)}

@app.post("/queues")
async def create_queue(name: str, queue_type: QueueType = QueueType.FIFO):
    """Create message queue"""
    queue = event_bus.create_queue(name, queue_type)
    return {"name": queue.name, "type": queue.queue_type.value, "size": queue.size()}

@app.get("/queues")
async def list_queues():
    """List all queues"""
    queues = []
    for name, queue in event_bus.message_queues.items():
        queues.append({
            "name": name,
            "type": queue.queue_type.value,
            "size": queue.size()
        })
    return {"queues": queues}

@app.post("/queues/{queue_name}/enqueue")
async def enqueue_message(queue_name: str, payload: Dict[str, Any], 
                         priority: MessagePriority = MessagePriority.NORMAL,
                         delay_seconds: int = 0):
    """Enqueue message"""
    queue = event_bus.get_queue(queue_name)
    if not queue:
        raise HTTPException(status_code=404, detail="Queue not found")
    
    delay_until = None
    if delay_seconds > 0:
        delay_until = datetime.now() + timedelta(seconds=delay_seconds)
    
    message = Message(
        queue_name=queue_name,
        payload=payload,
        priority=priority,
        delay_until=delay_until
    )
    
    await queue.enqueue(message)
    return {"message_id": message.id, "queue_size": queue.size()}

@app.post("/queues/{queue_name}/dequeue")
async def dequeue_message(queue_name: str):
    """Dequeue message"""
    queue = event_bus.get_queue(queue_name)
    if not queue:
        raise HTTPException(status_code=404, detail="Queue not found")
    
    message = await queue.dequeue()
    if not message:
        return {"message": "No messages in queue"}
    
    return message.dict()

@app.get("/queues/{queue_name}/peek")
async def peek_queue(queue_name: str):
    """Peek at next message"""
    queue = event_bus.get_queue(queue_name)
    if not queue:
        raise HTTPException(status_code=404, detail="Queue not found")
    
    message = queue.peek()
    if not message:
        return {"message": "No messages in queue"}
    
    return message.dict()

# Demo endpoints
@app.post("/demo/event-sourcing-user")
async def demo_event_sourcing():
    """Demonstrate event sourcing with user aggregate"""
    
    # Create user aggregate
    user_id = str(uuid.uuid4())
    user = UserAggregate(user_id)
    
    # Create user
    user.create_user("john_doe", "john@example.com")
    
    # Update email
    user.update_email("john.doe@example.com")
    
    # Get uncommitted events
    events = user.get_uncommitted_events()
    
    # Publish events
    published_results = []
    for event in events:
        results = await event_bus.publish(event)
        published_results.append({
            "event_type": event.event_type.value,
            "event_id": event.id,
            "subscriber_count": len(results)
        })
    
    # Mark as committed
    user.mark_events_committed()
    
    return {
        "user_id": user_id,
        "current_state": {
            "username": user.username,
            "email": user.email,
            "is_active": user.is_active,
            "version": user.version
        },
        "events_published": len(events),
        "publish_results": published_results
    }

@app.post("/demo/message-queues")
async def demo_message_queues():
    """Demonstrate different queue types"""
    
    results = {}
    
    # Create different queue types
    fifo_queue = event_bus.create_queue("fifo_queue", QueueType.FIFO)
    priority_queue = event_bus.create_queue("priority_queue", QueueType.PRIORITY)
    delayed_queue = event_bus.create_queue("delayed_queue", QueueType.DELAYED)
    
    # Enqueue messages
    messages = [
        {"payload": {"msg": "Message 1"}, "priority": MessagePriority.LOW},
        {"payload": {"msg": "Message 2"}, "priority": MessagePriority.HIGH},
        {"payload": {"msg": "Message 3"}, "priority": MessagePriority.NORMAL},
        {"payload": {"msg": "Message 4"}, "priority": MessagePriority.CRITICAL}
    ]
    
    # Test FIFO queue
    for msg in messages:
        message = Message(queue_name="fifo_queue", payload=msg["payload"], priority=msg["priority"])
        await fifo_queue.enqueue(message)
    
    # Test priority queue
    for msg in messages:
        message = Message(queue_name="priority_queue", payload=msg["payload"], priority=msg["priority"])
        await priority_queue.enqueue(message)
    
    # Test delayed queue
    for i, msg in enumerate(messages):
        delay = datetime.now() + timedelta(seconds=i * 2)
        message = Message(queue_name="delayed_queue", payload=msg["payload"], priority=msg["priority"], delay_until=delay)
        await delayed_queue.enqueue(message)
    
    results["queue_sizes"] = {
        "fifo_queue": fifo_queue.size(),
        "priority_queue": priority_queue.size(),
        "delayed_queue": delayed_queue.size()
    }
    
    # Dequeue from FIFO and priority to show ordering
    fifo_dequeued = []
    for _ in range(min(3, fifo_queue.size())):
        msg = await fifo_queue.dequeue()
        if msg:
            fifo_dequeued.append(msg.payload["msg"])
    
    priority_dequeued = []
    for _ in range(min(3, priority_queue.size())):
        msg = await priority_queue.dequeue()
        if msg:
            priority_dequeued.append(msg.payload["msg"])
    
    results["dequeue_order"] = {
        "fifo": fifo_dequeued,
        "priority": priority_dequeued
    }
    
    return {
        "message": "Message queue demonstration completed",
        "results": results,
        "explanation": {
            "fifo": "Messages dequeued in order they were enqueued",
            "priority": "Critical messages dequeued first",
            "delayed": "Messages delayed until specified time"
        }
    }

@app.post("/demo/event-driven-flow")
async def demo_event_driven_flow():
    """Demonstrate complete event-driven flow"""
    
    # Setup subscribers
    email_sub = event_bus.subscribe(EventType.USER_CREATED, "email_service", "/send-welcome")
    audit_sub = event_bus.subscribe(EventType.USER_CREATED, "audit_service", "/log-event")
    notification_sub = event_bus.subscribe(EventType.ORDER_CREATED, "notification_service", "/send-notification")
    
    # Create user event
    user_event = Event(
        event_type=EventType.USER_CREATED,
        aggregate_id=str(uuid.uuid4()),
        data={"username": "demo_user", "email": "demo@example.com"}
    )
    
    # Create order event
    order_event = Event(
        event_type=EventType.ORDER_CREATED,
        aggregate_id=str(uuid.uuid4()),
        data={"user_id": user_event.aggregate_id, "total": 99.99}
    )
    
    # Publish events
    user_results = await event_bus.publish(user_event)
    order_results = await event_bus.publish(order_event)
    
    return {
        "message": "Event-driven flow completed",
        "subscribers_created": 3,
        "events_published": 2,
        "user_event_results": {
            "event_id": user_event.id,
            "subscriber_count": len(user_results),
            "success_count": sum(user_results)
        },
        "order_event_results": {
            "event_id": order_event.id,
            "subscriber_count": len(order_results),
            "success_count": sum(order_results)
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Event-Driven Architecture & Message Queues",
        "event_types": [t.value for t in EventType],
        "message_priorities": [p.value for p in MessagePriority],
        "queue_types": [q.value for q in QueueType],
        "endpoints": {
            "events": {
                "publish": "POST /events/publish",
                "subscribe": "POST /events/subscribe",
                "unsubscribe": "DELETE /events/unsubscribe/{subscription_id}",
                "aggregate_events": "GET /events/aggregate/{aggregate_id}",
                "type_events": "GET /events/type/{event_type}"
            },
            "queues": {
                "create": "POST /queues",
                "list": "GET /queues",
                "enqueue": "POST /queues/{queue_name}/enqueue",
                "dequeue": "POST /queues/{queue_name}/dequeue",
                "peek": "GET /queues/{queue_name}/peek"
            }
        },
        "demo": {
            "event_sourcing": "/demo/event-sourcing-user",
            "message_queues": "/demo/message-queues",
            "event_driven_flow": "/demo/event-driven-flow"
        },
        "features": [
            "Event sourcing",
            "Message queues",
            "Event subscriptions",
            "Priority queuing",
            "Delayed messaging",
            "Event store",
            "Aggregate patterns"
        ],
        "patterns": {
            "event_sourcing": "Store all changes as events",
            "message_queue": "Decoupled asynchronous communication",
            "event_bus": "Centralized event distribution",
            "cqrs": "Command Query Responsibility Segregation"
        }
    }

if __name__ == "__main__":
    import uvicorn
    from datetime import timedelta
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
