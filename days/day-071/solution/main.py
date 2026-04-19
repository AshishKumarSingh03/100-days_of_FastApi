"""
Day 071 Solution: Advanced API Event Sourcing
Demonstrates sophisticated event sourcing patterns and CQRS implementation.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Event Sourcing",
    description="Sophisticated event sourcing patterns and CQRS implementation demonstration",
    version="1.0.0"
)

# Enums
class EventType(str, Enum):
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    ORDER_CREATED = "order_created"
    ORDER_UPDATED = "order_updated"
    ORDER_CANCELLED = "order_cancelled"
    PAYMENT_PROCESSED = "payment_processed"
    PAYMENT_FAILED = "payment_failed"

class AggregateType(str, Enum):
    USER = "user"
    ORDER = "order"
    PAYMENT = "payment"

class CommandStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

# Models
class Event(BaseModel):
    id: str
    aggregate_id: str
    aggregate_type: AggregateType
    event_type: EventType
    event_data: Dict[str, Any]
    version: int
    timestamp: datetime = Field(default_factory=datetime.now)
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None

class Command(BaseModel):
    id: str
    command_type: str
    aggregate_id: str
    command_data: Dict[str, Any]
    status: CommandStatus = CommandStatus.PENDING
    timestamp: datetime = Field(default_factory=datetime.now)
    correlation_id: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

class Aggregate(BaseModel):
    id: str
    type: AggregateType
    version: int
    current_state: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class Snapshot(BaseModel):
    id: str
    aggregate_id: str
    aggregate_type: AggregateType
    version: int
    state: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.now)

class Projection(BaseModel):
    id: str
    name: str
    last_processed_event_id: str
    state: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

# Event Sourcing Manager
class EventSourcingManager:
    def __init__(self):
        self.events = {}
        self.commands = {}
        self.aggregates = {}
        self.snapshots = {}
        self.projections = {}
        self.next_event_id = 1
        self.next_command_id = 1
        self.next_snapshot_id = 1
        self.next_projection_id = 1
    
    def create_command(self, command_type: str, aggregate_id: str,
                      command_data: Dict[str, Any],
                      correlation_id: str = None) -> str:
        """Create a new command"""
        command_id = f"cmd_{self.next_command_id:06d}"
        self.next_command_id += 1
        
        command = Command(
            id=command_id,
            command_type=command_type,
            aggregate_id=aggregate_id,
            command_data=command_data,
            correlation_id=correlation_id
        )
        
        self.commands[command_id] = command
        return command_id
    
    async def process_command(self, command_id: str) -> Dict[str, Any]:
        """Process a command and generate events"""
        command = self.commands.get(command_id)
        if not command:
            raise ValueError("Command not found")
        
        command.status = CommandStatus.PROCESSING
        
        try:
            # Get or create aggregate
            aggregate = self.aggregates.get(command.aggregate_id)
            if not aggregate:
                aggregate = self._create_aggregate(command.aggregate_id, command.command_type)
            
            # Process command based on type
            events = await self._handle_command(command, aggregate)
            
            # Apply events to aggregate
            for event in events:
                aggregate = self._apply_event_to_aggregate(aggregate, event)
                self.events[event.id] = event
            
            # Update aggregate
            self.aggregates[aggregate.id] = aggregate
            
            # Update projections
            await self._update_projections(events)
            
            # Update command status
            command.status = CommandStatus.COMPLETED
            command.result = {"events_created": len(events), "aggregate_version": aggregate.version}
            
            return {
                "command_id": command_id,
                "status": "completed",
                "events_created": len(events),
                "aggregate_version": aggregate.version
            }
        
        except Exception as e:
            command.status = CommandStatus.FAILED
            command.error_message = str(e)
            raise
    
    def _create_aggregate(self, aggregate_id: str, command_type: str) -> Aggregate:
        """Create a new aggregate"""
        aggregate_type = self._determine_aggregate_type(command_type)
        
        aggregate = Aggregate(
            id=aggregate_id,
            type=aggregate_type,
            version=0,
            current_state={}
        )
        
        return aggregate
    
    def _determine_aggregate_type(self, command_type: str) -> AggregateType:
        """Determine aggregate type from command type"""
        if "user" in command_type.lower():
            return AggregateType.USER
        elif "order" in command_type.lower():
            return AggregateType.ORDER
        elif "payment" in command_type.lower():
            return AggregateType.PAYMENT
        else:
            return AggregateType.USER  # Default
    
    async def _handle_command(self, command: Command, aggregate: Aggregate) -> List[Event]:
        """Handle command and generate events"""
        events = []
        
        if command.command_type == "create_user":
            event = Event(
                id=f"evt_{self.next_event_id:06d}",
                self.next_event_id += 1,
                aggregate_id=aggregate.id,
                aggregate_type=AggregateType.USER,
                event_type=EventType.USER_CREATED,
                event_data=command.command_data,
                version=aggregate.version + 1,
                correlation_id=command.correlation_id,
                causation_id=command.id
            )
            events.append(event)
        
        elif command.command_type == "update_user":
            event = Event(
                id=f"evt_{self.next_event_id:06d}",
                self.next_event_id += 1,
                aggregate_id=aggregate.id,
                aggregate_type=AggregateType.USER,
                event_type=EventType.USER_UPDATED,
                event_data=command.command_data,
                version=aggregate.version + 1,
                correlation_id=command.correlation_id,
                causation_id=command.id
            )
            events.append(event)
        
        elif command.command_type == "create_order":
            event = Event(
                id=f"evt_{self.next_event_id:06d}",
                self.next_event_id += 1,
                aggregate_id=aggregate.id,
                aggregate_type=AggregateType.ORDER,
                event_type=EventType.ORDER_CREATED,
                event_data=command.command_data,
                version=aggregate.version + 1,
                correlation_id=command.correlation_id,
                causation_id=command.id
            )
            events.append(event)
        
        elif command.command_type == "process_payment":
            # Simulate payment processing
            payment_success = command.command_data.get("amount", 0) > 0
            
            if payment_success:
                event = Event(
                    id=f"evt_{self.next_event_id:06d}",
                    self.next_event_id += 1,
                    aggregate_id=aggregate.id,
                    aggregate_type=AggregateType.PAYMENT,
                    event_type=EventType.PAYMENT_PROCESSED,
                    event_data=command.command_data,
                    version=aggregate.version + 1,
                    correlation_id=command.correlation_id,
                    causation_id=command.id
                )
            else:
                event = Event(
                    id=f"evt_{self.next_event_id:06d}",
                    self.next_event_id += 1,
                    aggregate_id=aggregate.id,
                    aggregate_type=AggregateType.PAYMENT,
                    event_type=EventType.PAYMENT_FAILED,
                    event_data=command.command_data,
                    version=aggregate.version + 1,
                    correlation_id=command.correlation_id,
                    causation_id=command.id
                )
            
            events.append(event)
        
        return events
    
    def _apply_event_to_aggregate(self, aggregate: Aggregate, event: Event) -> Aggregate:
        """Apply event to aggregate state"""
        if event.event_type == EventType.USER_CREATED:
            aggregate.current_state = {
                "id": event.aggregate_id,
                "name": event.event_data.get("name"),
                "email": event.event_data.get("email"),
                "created_at": event.timestamp.isoformat()
            }
        
        elif event.event_type == EventType.USER_UPDATED:
            aggregate.current_state.update(event.event_data)
            aggregate.current_state["updated_at"] = event.timestamp.isoformat()
        
        elif event.event_type == EventType.ORDER_CREATED:
            aggregate.current_state = {
                "id": event.aggregate_id,
                "user_id": event.event_data.get("user_id"),
                "items": event.event_data.get("items", []),
                "total": event.event_data.get("total", 0),
                "status": "created",
                "created_at": event.timestamp.isoformat()
            }
        
        elif event.event_type == EventType.PAYMENT_PROCESSED:
            aggregate.current_state = {
                "id": event.aggregate_id,
                "order_id": event.event_data.get("order_id"),
                "amount": event.event_data.get("amount"),
                "status": "processed",
                "processed_at": event.timestamp.isoformat()
            }
        
        elif event.event_type == EventType.PAYMENT_FAILED:
            aggregate.current_state = {
                "id": event.aggregate_id,
                "order_id": event.event_data.get("order_id"),
                "amount": event.event_data.get("amount"),
                "status": "failed",
                "failed_at": event.timestamp.isoformat(),
                "error": event.event_data.get("error", "Payment failed")
            }
        
        aggregate.version = event.version
        aggregate.updated_at = event.timestamp
        
        return aggregate
    
    async def _update_projections(self, events: List[Event]):
        """Update read model projections"""
        for event in events:
            # Update user projection
            if event.event_type in [EventType.USER_CREATED, EventType.USER_UPDATED]:
                await self._update_user_projection(event)
            
            # Update order projection
            elif event.event_type == EventType.ORDER_CREATED:
                await self._update_order_projection(event)
            
            # Update payment projection
            elif event.event_type in [EventType.PAYMENT_PROCESSED, EventType.PAYMENT_FAILED]:
                await self._update_payment_projection(event)
    
    async def _update_user_projection(self, event: Event):
        """Update user read model projection"""
        projection_id = "user_projection"
        
        if projection_id not in self.projections:
            self.projections[projection_id] = Projection(
                id=projection_id,
                name="User Projection",
                last_processed_event_id="",
                state={}
            )
        
        projection = self.projections[projection_id]
        user_data = event.event_data.copy()
        user_data["id"] = event.aggregate_id
        
        if event.event_type == EventType.USER_CREATED:
            projection.state["users"] = projection.state.get("users", [])
            projection.state["users"].append(user_data)
        elif event.event_type == EventType.USER_UPDATED:
            users = projection.state.get("users", [])
            for i, user in enumerate(users):
                if user["id"] == event.aggregate_id:
                    users[i].update(user_data)
                    break
        
        projection.last_processed_event_id = event.id
        projection.updated_at = event.timestamp
    
    async def _update_order_projection(self, event: Event):
        """Update order read model projection"""
        projection_id = "order_projection"
        
        if projection_id not in self.projections:
            self.projections[projection_id] = Projection(
                id=projection_id,
                name="Order Projection",
                last_processed_event_id="",
                state={"orders": [], "order_stats": {}}
            )
        
        projection = self.projections[projection_id]
        order_data = event.event_data.copy()
        order_data["id"] = event.aggregate_id
        
        projection.state["orders"].append(order_data)
        
        # Update statistics
        total_orders = len(projection.state["orders"])
        total_value = sum(order.get("total", 0) for order in projection.state["orders"])
        
        projection.state["order_stats"] = {
            "total_orders": total_orders,
            "total_value": total_value,
            "average_order_value": total_value / total_orders if total_orders > 0 else 0
        }
        
        projection.last_processed_event_id = event.id
        projection.updated_at = event.timestamp
    
    async def _update_payment_projection(self, event: Event):
        """Update payment read model projection"""
        projection_id = "payment_projection"
        
        if projection_id not in self.projections:
            self.projections[projection_id] = Projection(
                id=projection_id,
                name="Payment Projection",
                last_processed_event_id="",
                state={"payments": [], "payment_stats": {}}
            )
        
        projection = self.projections[projection_id]
        payment_data = event.event_data.copy()
        payment_data["id"] = event.aggregate_id
        payment_data["status"] = "processed" if event.event_type == EventType.PAYMENT_PROCESSED else "failed"
        
        projection.state["payments"].append(payment_data)
        
        # Update statistics
        payments = projection.state["payments"]
        processed_payments = [p for p in payments if p["status"] == "processed"]
        failed_payments = [p for p in payments if p["status"] == "failed"]
        
        total_processed = sum(p.get("amount", 0) for p in processed_payments)
        
        projection.state["payment_stats"] = {
            "total_payments": len(payments),
            "processed_payments": len(processed_payments),
            "failed_payments": len(failed_payments),
            "success_rate": len(processed_payments) / len(payments) if payments else 0,
            "total_processed_amount": total_processed
        }
        
        projection.last_processed_event_id = event.id
        projection.updated_at = event.timestamp
    
    def get_events_by_aggregate(self, aggregate_id: str) -> List[Event]:
        """Get all events for an aggregate"""
        return [event for event in self.events.values() if event.aggregate_id == aggregate_id]
    
    def get_aggregate_state(self, aggregate_id: str) -> Optional[Aggregate]:
        """Get current aggregate state"""
        return self.aggregates.get(aggregate_id)
    
    def get_projection(self, projection_name: str) -> Optional[Projection]:
        """Get projection state"""
        for projection in self.projections.values():
            if projection.name == projection_name:
                return projection
        return None
    
    def replay_events(self, aggregate_id: str, from_version: int = 1) -> Aggregate:
        """Replay events to rebuild aggregate state"""
        events = self.get_events_by_aggregate(aggregate_id)
        events = [e for e in events if e.version >= from_version]
        events.sort(key=lambda x: x.version)
        
        # Create new aggregate
        aggregate = Aggregate(
            id=aggregate_id,
            type=events[0].aggregate_type if events else AggregateType.USER,
            version=0,
            current_state={}
        )
        
        # Apply events
        for event in events:
            aggregate = self._apply_event_to_aggregate(aggregate, event)
        
        return aggregate
    
    def create_snapshot(self, aggregate_id: str) -> str:
        """Create aggregate snapshot"""
        aggregate = self.aggregates.get(aggregate_id)
        if not aggregate:
            raise ValueError("Aggregate not found")
        
        snapshot_id = f"snapshot_{self.next_snapshot_id:06d}"
        self.next_snapshot_id += 1
        
        snapshot = Snapshot(
            id=snapshot_id,
            aggregate_id=aggregate_id,
            aggregate_type=aggregate.type,
            version=aggregate.version,
            state=aggregate.current_state.copy()
        )
        
        self.snapshots[snapshot_id] = snapshot
        return snapshot_id
    
    def get_event_sourcing_stats(self) -> Dict[str, Any]:
        """Get event sourcing statistics"""
        total_events = len(self.events)
        total_commands = len(self.commands)
        total_aggregates = len(self.aggregates)
        total_snapshots = len(self.snapshots)
        total_projections = len(self.projections)
        
        # Event type distribution
        event_type_counts = {}
        for event in self.events.values():
            event_type = event.event_type.value
            event_type_counts[event_type] = event_type_counts.get(event_type, 0) + 1
        
        # Aggregate type distribution
        aggregate_type_counts = {}
        for aggregate in self.aggregates.values():
            agg_type = aggregate.type.value
            aggregate_type_counts[agg_type] = aggregate_type_counts.get(agg_type, 0) + 1
        
        return {
            "total_events": total_events,
            "total_commands": total_commands,
            "total_aggregates": total_aggregates,
            "total_snapshots": total_snapshots,
            "total_projections": total_projections,
            "event_type_distribution": event_type_counts,
            "aggregate_type_distribution": aggregate_type_counts,
            "average_events_per_aggregate": total_events / total_aggregates if total_aggregates > 0 else 0
        }

# Initialize event sourcing manager
event_manager = EventSourcingManager()

# API Endpoints
@app.post("/commands")
async def create_command(command_type: str, aggregate_id: str,
                      command_data: Dict[str, Any],
                      correlation_id: str = None):
    """Create a new command"""
    command_id = event_manager.create_command(command_type, aggregate_id, command_data, correlation_id)
    return {"command_id": command_id, "message": "Command created successfully"}

@app.post("/commands/{command_id}/process")
async def process_command(command_id: str):
    """Process a command"""
    result = await event_manager.process_command(command_id)
    return result

@app.get("/aggregates/{aggregate_id}")
async def get_aggregate(aggregate_id: str):
    """Get aggregate current state"""
    aggregate = event_manager.get_aggregate_state(aggregate_id)
    if not aggregate:
        raise HTTPException(status_code=404, detail="Aggregate not found")
    
    return aggregate.dict()

@app.get("/aggregates/{aggregate_id}/events")
async def get_aggregate_events(aggregate_id: str):
    """Get all events for an aggregate"""
    events = event_manager.get_events_by_aggregate(aggregate_id)
    return {"aggregate_id": aggregate_id, "events": [event.dict() for event in events]}

@app.post("/aggregates/{aggregate_id}/replay")
async def replay_aggregate_events(aggregate_id: str, from_version: int = 1):
    """Replay events to rebuild aggregate state"""
    aggregate = event_manager.replay_events(aggregate_id, from_version)
    return aggregate.dict()

@app.post("/aggregates/{aggregate_id}/snapshot")
async def create_aggregate_snapshot(aggregate_id: str):
    """Create aggregate snapshot"""
    snapshot_id = event_manager.create_snapshot(aggregate_id)
    return {"snapshot_id": snapshot_id, "message": "Snapshot created successfully"}

@app.get("/projections/{projection_name}")
async def get_projection(projection_name: str):
    """Get projection state"""
    projection = event_manager.get_projection(projection_name)
    if not projection:
        raise HTTPException(status_code=404, detail="Projection not found")
    
    return projection.dict()

@app.get("/stats")
async def get_event_sourcing_stats():
    """Get event sourcing statistics"""
    return event_manager.get_event_sourcing_stats()

# Demo endpoints
@app.post("/demo/user-lifecycle")
async def user_lifecycle_demo():
    """Demonstrate complete user lifecycle with event sourcing"""
    
    # Create user command
    create_command_id = event_manager.create_command(
        "create_user",
        "user_123",
        {"name": "John Doe", "email": "john@example.com"}
    )
    
    # Process create command
    create_result = await event_manager.process_command(create_command_id)
    
    # Update user command
    update_command_id = event_manager.create_command(
        "update_user",
        "user_123",
        {"name": "John Smith", "email": "john.smith@example.com"}
    )
    
    # Process update command
    update_result = await event_manager.process_command(update_command_id)
    
    # Get aggregate state
    aggregate = event_manager.get_aggregate_state("user_123")
    
    # Get events
    events = event_manager.get_events_by_aggregate("user_123")
    
    # Get projection
    projection = event_manager.get_projection("User Projection")
    
    return {
        "message": "User lifecycle demonstration completed",
        "create_command_result": create_result,
        "update_command_result": update_result,
        "aggregate_state": aggregate.dict() if aggregate else None,
        "events": [event.dict() for event in events],
        "projection_state": projection.dict() if projection else None
    }

@app.post("/demo/order-processing")
async def order_processing_demo():
    """Demonstrate order processing with event sourcing"""
    
    # Create order command
    order_command_id = event_manager.create_command(
        "create_order",
        "order_456",
        {
            "user_id": "user_123",
            "items": [
                {"product_id": "prod_1", "quantity": 2, "price": 29.99},
                {"product_id": "prod_2", "quantity": 1, "price": 49.99}
            ],
            "total": 109.97
        }
    )
    
    # Process order command
    order_result = await event_manager.process_command(order_command_id)
    
    # Process payment command
    payment_command_id = event_manager.create_command(
        "process_payment",
        "payment_789",
        {
            "order_id": "order_456",
            "amount": 109.97,
            "payment_method": "credit_card"
        }
    )
    
    # Process payment command
    payment_result = await event_manager.process_command(payment_command_id)
    
    # Get projections
    order_projection = event_manager.get_projection("Order Projection")
    payment_projection = event_manager.get_projection("Payment Projection")
    
    return {
        "message": "Order processing demonstration completed",
        "order_result": order_result,
        "payment_result": payment_result,
        "order_projection": order_projection.dict() if order_projection else None,
        "payment_projection": payment_projection.dict() if payment_projection else None
    }

@app.post("/demo/event-replay")
async def event_replay_demo():
    """Demonstrate event replay functionality"""
    
    # Create multiple events for an aggregate
    aggregate_id = "replay_test"
    
    commands = [
        ("create_user", {"name": "Alice", "email": "alice@example.com"}),
        ("update_user", {"name": "Alice Johnson", "phone": "123-456-7890"}),
        ("update_user", {"name": "Alice Smith", "address": "123 Main St"})
    ]
    
    for command_type, command_data in commands:
        command_id = event_manager.create_command(command_type, aggregate_id, command_data)
        await event_manager.process_command(command_id)
    
    # Get current state
    current_aggregate = event_manager.get_aggregate_state(aggregate_id)
    
    # Replay from version 2
    replayed_aggregate = event_manager.replay_events(aggregate_id, from_version=2)
    
    return {
        "message": "Event replay demonstration completed",
        "aggregate_id": aggregate_id,
        "current_state": current_aggregate.dict() if current_aggregate else None,
        "replayed_state": replayed_aggregate.dict(),
        "events_processed": len(event_manager.get_events_by_aggregate(aggregate_id))
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Event Sourcing",
        "event_types": [t.value for t in EventType],
        "aggregate_types": [t.value for t in AggregateType],
        "command_statuses": [s.value for s in CommandStatus],
        "endpoints": {
            "commands": {
                "create": "POST /commands",
                "process": "POST /commands/{command_id}/process"
            },
            "aggregates": {
                "get": "GET /aggregates/{aggregate_id}",
                "events": "GET /aggregates/{aggregate_id}/events",
                "replay": "POST /aggregates/{aggregate_id}/replay",
                "snapshot": "POST /aggregates/{aggregate_id}/snapshot"
            },
            "projections": {
                "get": "GET /projections/{projection_name}"
            },
            "stats": "GET /stats"
        },
        "demo": {
            "user_lifecycle": "/demo/user-lifecycle",
            "order_processing": "/demo/order-processing",
            "event_replay": "/demo/event-replay"
        },
        "features": [
            "Event sourcing with immutable events",
            "Command processing and validation",
            "Aggregate state management",
            "CQRS pattern implementation",
            "Read model projections",
            "Event replay functionality",
            "Snapshot creation",
            "Correlation and causation tracking"
        ],
        "event_sourcing_concepts": {
            "events": "Immutable record of state changes",
            "aggregates": "Consistency boundaries",
            "commands": "Intent to change state",
            "projections": "Read models for queries",
            "snapshots": "Performance optimization",
            "replay": "State reconstruction from events"
        },
        "cqrs_benefits": {
            "scalability": "Separate read and write models",
            "performance": "Optimized for specific operations",
            "flexibility": "Different data models for different needs",
            "auditability": "Complete event history",
            "debugging": "Event replay for troubleshooting"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
