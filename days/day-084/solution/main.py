"""
Day 084 Solution: Advanced API Message Queuing
Demonstrates sophisticated message queuing patterns and event streaming.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Message Queuing",
    description="Sophisticated message queuing patterns and event streaming demonstration",
    version="1.0.0"
)

# Enums
class QueueType(str, Enum):
    FIFO = "fifo"
    PRIORITY = "priority"
    DEAD_LETTER = "dead_letter"
    DELAYED = "delayed"
    TOPIC = "topic"

class MessageStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    ABANDONED = "abandoned"

class ConsumerType(str, Enum):
    PULL = "pull"
    PUSH = "push"
    WORKER = "worker"
    SUBSCRIBER = "subscriber"

# Models
class MessageQueue(BaseModel):
    id: str
    name: str
    queue_type: QueueType
    max_size: int
    current_size: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class Message(BaseModel):
    id: str
    queue_id: str
    payload: Dict[str, Any]
    priority: int = 0
    delay_seconds: int = 0
    retry_count: int = 0
    max_retries: int = 3
    status: MessageStatus
    created_at: datetime = Field(default_factory=datetime.now)
    scheduled_at: Optional[datetime] = None
    processed_at: Optional[datetime] = None

class Consumer(BaseModel):
    id: str
    name: str
    consumer_type: ConsumerType
    queue_id: str
    is_active: bool = True
    processed_count: int = 0
    failed_count: int = 0
    last_activity: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.now)

class QueueMetrics(BaseModel):
    id: str
    queue_id: str
    messages_processed: int = 0
    messages_failed: int = 0
    average_processing_time_ms: float = 0.0
    throughput_per_second: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.now)

# Message Queue Manager
class MessageQueueManager:
    def __init__(self):
        self.queues = {}
        self.messages = {}
        self.consumers = {}
        self.metrics = {}
        self.next_queue_id = 1
        self.next_message_id = 1
        self.next_consumer_id = 1
        self.next_metrics_id = 1
        
        # Initialize default queues
        self._initialize_default_queues()
    
    def _initialize_default_queues(self):
        """Initialize default message queues"""
        default_queues = [
            {
                "name": "High Priority Queue",
                "queue_type": QueueType.PRIORITY,
                "max_size": 1000
            },
            {
                "name": "Standard Queue",
                "queue_type": QueueType.FIFO,
                "max_size": 5000
            },
            {
                "name": "Dead Letter Queue",
                "queue_type": QueueType.DEAD_LETTER,
                "max_size": 2000
            },
            {
                "name": "Delayed Queue",
                "queue_type": QueueType.DELAYED,
                "max_size": 1000
            }
        ]
        
        for queue_config in default_queues:
            self.create_queue(**queue_config)
    
    def create_queue(self, name: str, queue_type: QueueType, max_size: int) -> str:
        """Create a message queue"""
        queue_id = f"queue_{self.next_queue_id:06d}"
        self.next_queue_id += 1
        
        queue = MessageQueue(
            id=queue_id,
            name=name,
            queue_type=queue_type,
            max_size=max_size
        )
        
        self.queues[queue_id] = queue
        return queue_id
    
    def send_message(self, queue_id: str, payload: Dict[str, Any],
                   priority: int = 0, delay_seconds: int = 0,
                   max_retries: int = 3) -> str:
        """Send a message to queue"""
        message_id = f"msg_{self.next_message_id:06d}"
        self.next_message_id += 1
        
        # Calculate scheduled time for delayed messages
        scheduled_at = None
        if delay_seconds > 0:
            scheduled_at = datetime.now() + timedelta(seconds=delay_seconds)
        
        message = Message(
            id=message_id,
            queue_id=queue_id,
            payload=payload,
            priority=priority,
            delay_seconds=delay_seconds,
            max_retries=max_retries,
            status=MessageStatus.PENDING,
            scheduled_at=scheduled_at
        )
        
        self.messages[message_id] = message
        
        # Update queue size
        queue = self.queues.get(queue_id)
        if queue:
            queue.current_size += 1
        
        # Start processing if consumer available
        asyncio.create_task(self._process_message_if_ready(message_id))
        
        return message_id
    
    async def _process_message_if_ready(self, message_id: str):
        """Process message if ready"""
        message = self.messages.get(message_id)
        if not message:
            return
        
        # Wait for scheduled time
        if message.scheduled_at:
            while datetime.now() < message.scheduled_at:
                await asyncio.sleep(1)
        
        # Find available consumer
        consumer = await self._get_available_consumer(message.queue_id)
        if not consumer:
            return
        
        # Process message
        await self._process_message(message_id, consumer.id)
    
    async def _get_available_consumer(self, queue_id: str) -> Optional[Consumer]:
        """Get available consumer for queue"""
        available_consumers = [
            consumer for consumer in self.consumers.values()
            if consumer.queue_id == queue_id and consumer.is_active
        ]
        
        if not available_consumers:
            return None
        
        # Return consumer with least processed messages (load balancing)
        return min(available_consumers, key=lambda c: c.processed_count)
    
    async def _process_message(self, message_id: str, consumer_id: str):
        """Process a message"""
        message = self.messages.get(message_id)
        consumer = self.consumers.get(consumer_id)
        
        if not message or not consumer:
            return
        
        message.status = MessageStatus.PROCESSING
        consumer.last_activity = datetime.now()
        
        try:
            # Simulate message processing
            processing_time = await self._simulate_message_processing(message)
            
            message.status = MessageStatus.COMPLETED
            message.processed_at = datetime.now()
            consumer.processed_count += 1
            
            # Update metrics
            await self._update_metrics(message.queue_id, processing_time, True)
            
        except Exception as e:
            message.status = MessageStatus.FAILED
            message.retry_count += 1
            consumer.failed_count += 1
            
            # Update metrics
            await self._update_metrics(message.queue_id, 0, False)
            
            # Retry logic
            if message.retry_count < message.max_retries:
                await asyncio.sleep(2 ** message.retry_count)  # Exponential backoff
                await self._process_message(message_id, consumer_id)
            else:
                # Send to dead letter queue
                await self._send_to_dead_letter_queue(message)
                message.status = MessageStatus.ABANDONED
    
    async def _simulate_message_processing(self, message: Message) -> float:
        """Simulate message processing time"""
        # Simulate different processing times based on payload size
        payload_size = len(str(message.payload))
        processing_time = 0.1 + (payload_size / 1000)  # Base time + payload size factor
        
        await asyncio.sleep(processing_time)
        return processing_time * 1000  # Convert to milliseconds
    
    async def _send_to_dead_letter_queue(self, message: Message):
        """Send failed message to dead letter queue"""
        dead_letter_queues = [
            queue for queue in self.queues.values()
            if queue.queue_type == QueueType.DEAD_LETTER
        ]
        
        if dead_letter_queues:
            dead_letter_queue = dead_letter_queues[0]
            
            # Create new message for dead letter queue
            dead_letter_message_id = f"msg_{self.next_message_id:06d}"
            self.next_message_id += 1
            
            dead_letter_message = Message(
                id=dead_letter_message_id,
                queue_id=dead_letter_queue.id,
                payload={
                    "original_message": message.payload,
                    "original_queue_id": message.queue_id,
                    "failure_reason": "max_retries_exceeded",
                    "retry_count": message.retry_count
                },
                status=MessageStatus.PENDING
            )
            
            self.messages[dead_letter_message_id] = dead_letter_message
            dead_letter_queue.current_size += 1
    
    async def _update_metrics(self, queue_id: str, processing_time_ms: float, success: bool):
        """Update queue metrics"""
        metrics_id = f"metrics_{self.next_metrics_id:06d}"
        self.next_metrics_id += 1
        
        # Get existing metrics or create new
        existing_metrics = [
            metric for metric in self.metrics.values()
            if metric.queue_id == queue_id
        ]
        
        if existing_metrics:
            metrics = existing_metrics[0]
            messages_processed = metrics.messages_processed + 1
            
            if success:
                total_processing_time = (metrics.average_processing_time_ms * (messages_processed - 1)) + processing_time_ms
                metrics.average_processing_time_ms = total_processing_time / messages_processed
            else:
                metrics.messages_failed += 1
        else:
            metrics = QueueMetrics(
                id=metrics_id,
                queue_id=queue_id,
                messages_processed=1,
                messages_failed=0 if success else 1,
                average_processing_time_ms=processing_time_ms
            )
            
            self.metrics[metrics_id] = metrics
    
    def create_consumer(self, name: str, consumer_type: ConsumerType,
                       queue_id: str) -> str:
        """Create a message consumer"""
        consumer_id = f"consumer_{self.next_consumer_id:06d}"
        self.next_consumer_id += 1
        
        consumer = Consumer(
            id=consumer_id,
            name=name,
            consumer_type=consumer_type,
            queue_id=queue_id
        )
        
        self.consumers[consumer_id] = consumer
        return consumer_id
    
    def get_queue_status(self, queue_id: str) -> Optional[Dict[str, Any]]:
        """Get queue status"""
        queue = self.queues.get(queue_id)
        if not queue:
            return None
        
        # Get messages for this queue
        queue_messages = [
            message for message in self.messages.values()
            if message.queue_id == queue_id
        ]
        
        # Status distribution
        status_counts = {}
        for message in queue_messages:
            status = message.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Calculate queue depth
        pending_messages = len([m for m in queue_messages if m.status == MessageStatus.PENDING])
        
        return {
            "queue": queue.dict(),
            "total_messages": len(queue_messages),
            "queue_depth": pending_messages,
            "status_distribution": status_counts,
            "utilization": (queue.current_size / queue.max_size) * 100 if queue.max_size > 0 else 0
        }
    
    def get_queue_metrics(self, queue_id: str) -> Optional[QueueMetrics]:
        """Get queue metrics"""
        for metrics in self.metrics.values():
            if metrics.queue_id == queue_id:
                return metrics
        return None
    
    def get_consumer_performance(self, consumer_id: str) -> Optional[Dict[str, Any]]:
        """Get consumer performance metrics"""
        consumer = self.consumers.get(consumer_id)
        if not consumer:
            return None
        
        total_processed = consumer.processed_count + consumer.failed_count
        success_rate = consumer.processed_count / total_processed if total_processed > 0 else 0
        
        return {
            "consumer": consumer.dict(),
            "total_processed": total_processed,
            "success_rate": success_rate,
            "failure_rate": 1 - success_rate,
            "last_activity": consumer.last_activity
        }

# Initialize message queue manager
queue_manager = MessageQueueManager()

# Create default consumers
for queue in queue_manager.queues.values():
    if queue.queue_type == QueueType.PRIORITY:
        queue_manager.create_consumer("Priority Worker", ConsumerType.WORKER, queue.id)
    elif queue.queue_type == QueueType.FIFO:
        queue_manager.create_consumer("Standard Worker", ConsumerType.WORKER, queue.id)
    elif queue.queue_type == QueueType.DEAD_LETTER:
        queue_manager.create_consumer("Dead Letter Handler", ConsumerType.WORKER, queue.id)

# API Endpoints
@app.post("/queues")
async def create_queue(name: str, queue_type: QueueType, max_size: int):
    """Create a message queue"""
    queue_id = queue_manager.create_queue(name, queue_type, max_size)
    return {"queue_id": queue_id, "message": "Queue created successfully"}

@app.get("/queues")
async def list_queues():
    """List all message queues"""
    return {"queues": [queue.dict() for queue in queue_manager.queues.values()]}

@app.post("/queues/{queue_id}/messages")
async def send_message(queue_id: str, payload: Dict[str, Any],
                   priority: int = 0, delay_seconds: int = 0,
                   max_retries: int = 3):
    """Send a message to queue"""
    message_id = queue_manager.send_message(
        queue_id, payload, priority, delay_seconds, max_retries
    )
    return {"message_id": message_id, "message": "Message sent successfully"}

@app.get("/queues/{queue_id}/messages")
async def get_queue_messages(queue_id: str, status: MessageStatus = None):
    """Get messages from queue"""
    queue_messages = [
        message for message in queue_manager.messages.values()
        if message.queue_id == queue_id
    ]
    
    if status:
        queue_messages = [m for m in queue_messages if m.status == status]
    
    return {
        "queue_id": queue_id,
        "messages": [message.dict() for message in queue_messages],
        "count": len(queue_messages)
    }

@app.get("/queues/{queue_id}/status")
async def get_queue_status(queue_id: str):
    """Get queue status"""
    status = queue_manager.get_queue_status(queue_id)
    if not status:
        raise HTTPException(status_code=404, detail="Queue not found")
    
    return status

@app.post("/consumers")
async def create_consumer(name: str, consumer_type: ConsumerType,
                       queue_id: str):
    """Create a message consumer"""
    consumer_id = queue_manager.create_consumer(name, consumer_type, queue_id)
    return {"consumer_id": consumer_id, "message": "Consumer created successfully"}

@app.get("/consumers")
async def list_consumers():
    """List all consumers"""
    return {"consumers": [consumer.dict() for consumer in queue_manager.consumers.values()]}

@app.get("/consumers/{consumer_id}/performance")
async def get_consumer_performance(consumer_id: str):
    """Get consumer performance metrics"""
    performance = queue_manager.get_consumer_performance(consumer_id)
    if not performance:
        raise HTTPException(status_code=404, detail="Consumer not found")
    
    return performance

@app.get("/queues/{queue_id}/metrics")
async def get_queue_metrics(queue_id: str):
    """Get queue metrics"""
    metrics = queue_manager.get_queue_metrics(queue_id)
    if not metrics:
        raise HTTPException(status_code=404, detail="Queue metrics not found")
    
    return metrics.dict()

# Demo endpoints
@app.post("/demo/priority-queue")
async def priority_queue_demo():
    """Demonstrate priority queue processing"""
    
    # Get priority queue
    priority_queue = None
    for queue in queue_manager.queues.values():
        if queue.queue_type == QueueType.PRIORITY:
            priority_queue = queue
            break
    
    if not priority_queue:
        return {"error": "Priority queue not found"}
    
    # Send messages with different priorities
    priority_messages = [
        {"payload": {"task": "Low priority task"}, "priority": 1},
        {"payload": {"task": "Normal priority task"}, "priority": 5},
        {"payload": {"task": "High priority task"}, "priority": 10},
        {"payload": {"task": "Critical priority task"}, "priority": 15}
    ]
    
    sent_messages = []
    for msg_data in priority_messages:
        message_id = queue_manager.send_message(
            priority_queue.id, msg_data["payload"], msg_data["priority"]
        )
        sent_messages.append({
            "message_id": message_id,
            "priority": msg_data["priority"],
            "payload": msg_data["payload"]
        })
    
    # Wait for processing
    await asyncio.sleep(3)
    
    # Get queue status
    queue_status = queue_manager.get_queue_status(priority_queue.id)
    
    return {
        "message": "Priority queue demonstration completed",
        "queue_id": priority_queue.id,
        "sent_messages": sent_messages,
        "queue_status": queue_status
    }

@app.post("/demo/delayed-queue")
async def delayed_queue_demo():
    """Demonstrate delayed message processing"""
    
    # Get delayed queue
    delayed_queue = None
    for queue in queue_manager.queues.values():
        if queue.queue_type == QueueType.DELAYED:
            delayed_queue = queue
            break
    
    if not delayed_queue:
        return {"error": "Delayed queue not found"}
    
    # Send delayed messages
    delayed_messages = [
        {"payload": {"task": "Process in 5 seconds"}, "delay_seconds": 5},
        {"payload": {"task": "Process in 10 seconds"}, "delay_seconds": 10},
        {"payload": {"task": "Process in 15 seconds"}, "delay_seconds": 15}
    ]
    
    sent_messages = []
    for msg_data in delayed_messages:
        message_id = queue_manager.send_message(
            delayed_queue.id, msg_data["payload"], delay_seconds=msg_data["delay_seconds"]
        )
        sent_messages.append({
            "message_id": message_id,
            "delay_seconds": msg_data["delay_seconds"],
            "payload": msg_data["payload"]
        })
    
    # Wait for processing
    await asyncio.sleep(20)
    
    # Get queue status
    queue_status = queue_manager.get_queue_status(delayed_queue.id)
    
    return {
        "message": "Delayed queue demonstration completed",
        "queue_id": delayed_queue.id,
        "sent_messages": sent_messages,
        "queue_status": queue_status
    }

@app.post("/demo/dead-letter-queue")
async def dead_letter_queue_demo():
    """Demonstrate dead letter queue handling"""
    
    # Get standard queue and dead letter queue
    standard_queue = None
    dead_letter_queue = None
    
    for queue in queue_manager.queues.values():
        if queue.queue_type == QueueType.FIFO and not standard_queue:
            standard_queue = queue
        elif queue.queue_type == QueueType.DEAD_LETTER:
            dead_letter_queue = queue
    
    if not standard_queue or not dead_letter_queue:
        return {"error": "Required queues not found"}
    
    # Send messages that will fail
    failing_messages = [
        {"payload": {"task": "This will fail"}, "max_retries": 2},
        {"payload": {"task": "This will also fail"}, "max_retries": 1}
    ]
    
    sent_messages = []
    for msg_data in failing_messages:
        message_id = queue_manager.send_message(
            standard_queue.id, msg_data["payload"], max_retries=msg_data["max_retries"]
        )
        sent_messages.append({
            "message_id": message_id,
            "payload": msg_data["payload"],
            "max_retries": msg_data["max_retries"]
        })
    
    # Wait for processing and retries
    await asyncio.sleep(10)
    
    # Get both queue statuses
    standard_status = queue_manager.get_queue_status(standard_queue.id)
    dead_letter_status = queue_manager.get_queue_status(dead_letter_queue.id)
    
    return {
        "message": "Dead letter queue demonstration completed",
        "standard_queue": {
            "queue_id": standard_queue.id,
            "status": standard_status
        },
        "dead_letter_queue": {
            "queue_id": dead_letter_queue.id,
            "status": dead_letter_status
        },
        "sent_messages": sent_messages
    }

@app.post("/demo/workload-distribution")
async def workload_distribution_demo():
    """Demonstrate workload distribution across consumers"""
    
    # Get a queue with multiple consumers
    target_queue = None
    queue_consumers = []
    
    for queue in queue_manager.queues.values():
        if queue.queue_type == QueueType.FIFO:
            target_queue = queue
            break
    
    for consumer in queue_manager.consumers.values():
        if consumer.queue_id == target_queue.id:
            queue_consumers.append(consumer)
    
    if not target_queue or len(queue_consumers) < 2:
        return {"error": "Insufficient consumers for demonstration"}
    
    # Send multiple messages
    workload_messages = []
    for i in range(20):
        message_id = queue_manager.send_message(
            target_queue.id, {"task": f"Task {i+1}", "batch_id": "demo_batch"}
        )
        workload_messages.append(message_id)
    
    # Wait for processing
    await asyncio.sleep(5)
    
    # Get consumer performance
    consumer_performances = []
    for consumer in queue_consumers:
        performance = queue_manager.get_consumer_performance(consumer.id)
        if performance:
            consumer_performances.append(performance)
    
    return {
        "message": "Workload distribution demonstration completed",
        "queue_id": target_queue.id,
        "consumers": len(queue_consumers),
        "messages_sent": len(workload_messages),
        "consumer_performances": consumer_performances,
        "load_balancing": "Round-robin based on processed count"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Message Queuing",
        "queue_types": [t.value for t in QueueType],
        "message_statuses": [s.value for s in MessageStatus],
        "consumer_types": [c.value for c in ConsumerType],
        "endpoints": {
            "queues": {
                "create": "POST /queues",
                "list": "GET /queues",
                "send_message": "POST /queues/{queue_id}/messages",
                "get_messages": "GET /queues/{queue_id}/messages",
                "get_status": "GET /queues/{queue_id}/status",
                "get_metrics": "GET /queues/{queue_id}/metrics"
            },
            "consumers": {
                "create": "POST /consumers",
                "list": "GET /consumers",
                "get_performance": "GET /consumers/{consumer_id}/performance"
            }
        },
        "demo": {
            "priority_queue": "/demo/priority-queue",
            "delayed_queue": "/demo/delayed-queue",
            "dead_letter_queue": "/demo/dead-letter-queue",
            "workload_distribution": "/demo/workload-distribution"
        },
        "features": [
            "Multiple queue types",
            "Priority message processing",
            "Delayed message scheduling",
            "Dead letter queue handling",
            "Consumer management",
            "Message retry logic",
            "Performance metrics",
            "Load balancing"
        ],
        "queueing_concepts": {
            "fifo": "First In, First Out processing",
            "priority": "Process based on message priority",
            "dead_letter": "Handle failed messages",
            "delayed": "Schedule future processing",
            "topic": "Publish-subscribe pattern"
        },
        "messaging_patterns": {
            "point_to_point": "Direct queue communication",
            "publish_subscribe": "Broadcast to multiple consumers",
            "request_reply": "Synchronous messaging",
            "competing_consumers": "Multiple consumers competing",
            "routing": "Direct messages to specific queues"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
