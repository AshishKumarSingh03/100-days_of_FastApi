"""
Day 085 Solution: Advanced API Event Streaming
Demonstrates sophisticated event streaming patterns and real-time processing.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Event Streaming",
    description="Sophisticated event streaming patterns and real-time processing demonstration",
    version="1.0.0"
)

# Enums
class EventType(str, Enum):
    USER_EVENT = "user_event"
    SYSTEM_EVENT = "system_event"
    BUSINESS_EVENT = "business_event"
    ERROR_EVENT = "error_event"
    METRIC_EVENT = "metric_event"

class StreamType(str, Enum):
    KAFKA = "kafka"
    REDIS_STREAMS = "redis_streams"
    AWS_KINESIS = "aws_kinesis"
    RABBITMQ = "rabbitmq"

class ProcessingMode(str, Enum):
    AT_LEAST_ONCE = "at_least_once"
    AT_MOST_ONCE = "at_most_once"
    EXACTLY_ONCE = "exactly_once"

# Models
class EventStream(BaseModel):
    id: str
    name: str
    stream_type: StreamType
    topic: str
    processing_mode: ProcessingMode
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class StreamEvent(BaseModel):
    id: str
    stream_id: str
    event_type: EventType
    event_data: Dict[str, Any]
    partition_key: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    processed: bool = False
    retry_count: int = 0

class StreamConsumer(BaseModel):
    id: str
    name: str
    stream_id: str
    consumer_group: str
    processing_mode: ProcessingMode
    is_active: bool = True
    last_offset: str = "0"
    processed_count: int = 0
    created_at: datetime = Field(default_factory=datetime.now)

class StreamProcessor(BaseModel):
    id: str
    name: str
    stream_id: str
    processing_function: str
    is_active: bool = True
    events_processed: int = 0
    errors_count: int = 0
    last_processed: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.now)

# Event Streaming Manager
class EventStreamManager:
    def __init__(self):
        self.streams = {}
        self.events = {}
        self.consumers = {}
        self.processors = {}
        self.next_stream_id = 1
        self.next_event_id = 1
        self.next_consumer_id = 1
        self.next_processor_id = 1
        
        # Initialize default streams
        self._initialize_default_streams()
    
    def _initialize_default_streams(self):
        """Initialize default event streams"""
        default_streams = [
            {
                "name": "User Activity Stream",
                "stream_type": StreamType.KAFKA,
                "topic": "user-activity",
                "processing_mode": ProcessingMode.AT_LEAST_ONCE
            },
            {
                "name": "System Metrics Stream",
                "stream_type": StreamType.REDIS_STREAMS,
                "topic": "system-metrics",
                "processing_mode": ProcessingMode.AT_MOST_ONCE
            },
            {
                "name": "Business Events Stream",
                "stream_type": StreamType.AWS_KINESIS,
                "topic": "business-events",
                "processing_mode": ProcessingMode.EXACTLY_ONCE
            },
            {
                "name": "Error Events Stream",
                "stream_type": StreamType.RABBITMQ,
                "topic": "error-events",
                "processing_mode": ProcessingMode.AT_LEAST_ONCE
            }
        ]
        
        for stream_config in default_streams:
            self.create_stream(**stream_config)
    
    def create_stream(self, name: str, stream_type: StreamType,
                    topic: str, processing_mode: ProcessingMode) -> str:
        """Create an event stream"""
        stream_id = f"stream_{self.next_stream_id:06d}"
        self.next_stream_id += 1
        
        stream = EventStream(
            id=stream_id,
            name=name,
            stream_type=stream_type,
            topic=topic,
            processing_mode=processing_mode
        )
        
        self.streams[stream_id] = stream
        return stream_id
    
    def publish_event(self, stream_id: str, event_type: EventType,
                    event_data: Dict[str, Any], partition_key: str = None) -> str:
        """Publish an event to stream"""
        event_id = f"event_{self.next_event_id:06d}"
        self.next_event_id += 1
        
        event = StreamEvent(
            id=event_id,
            stream_id=stream_id,
            event_type=event_type,
            event_data=event_data,
            partition_key=partition_key
        )
        
        self.events[event_id] = event
        
        # Start processing
        asyncio.create_task(self._process_event(event_id))
        
        return event_id
    
    async def _process_event(self, event_id: str):
        """Process an event"""
        event = self.events.get(event_id)
        if not event:
            return
        
        stream = self.streams.get(event.stream_id)
        if not stream:
            return
        
        # Find active processors for this stream
        processors = [
            processor for processor in self.processors.values()
            if processor.stream_id == event.stream_id and processor.is_active
        ]
        
        try:
            # Simulate event processing
            await self._simulate_event_processing(event, stream, processors)
            
            event.processed = True
            
            # Update processors
            for processor in processors:
                processor.events_processed += 1
                processor.last_processed = datetime.now()
            
        except Exception as e:
            event.retry_count += 1
            print(f"Event processing failed: {str(e)}")
            
            # Retry logic
            if event.retry_count < 3:
                await asyncio.sleep(2 ** event.retry_count)
                await self._process_event(event_id)
    
    async def _simulate_event_processing(self, event: StreamEvent,
                                     stream: EventStream,
                                     processors: List[StreamProcessor]):
        """Simulate event processing"""
        processing_time = 0.1 + (len(str(event.event_data)) / 10000)
        await asyncio.sleep(processing_time)
        
        # Simulate different processing based on event type
        if event.event_type == EventType.USER_EVENT:
            await self._process_user_event(event)
        elif event.event_type == EventType.SYSTEM_EVENT:
            await self._process_system_event(event)
        elif event.event_type == EventType.BUSINESS_EVENT:
            await self._process_business_event(event)
        elif event.event_type == EventType.ERROR_EVENT:
            await self._process_error_event(event)
        elif event.event_type == EventType.METRIC_EVENT:
            await self._process_metric_event(event)
    
    async def _process_user_event(self, event: StreamEvent):
        """Process user event"""
        await asyncio.sleep(0.05)
        # Simulate user event processing logic
        
    async def _process_system_event(self, event: StreamEvent):
        """Process system event"""
        await asyncio.sleep(0.03)
        # Simulate system event processing logic
        
    async def _process_business_event(self, event: StreamEvent):
        """Process business event"""
        await asyncio.sleep(0.1)
        # Simulate business event processing logic
        
    async def _process_error_event(self, event: StreamEvent):
        """Process error event"""
        await asyncio.sleep(0.02)
        # Simulate error event processing logic
        
    async def _process_metric_event(self, event: StreamEvent):
        """Process metric event"""
        await asyncio.sleep(0.04)
        # Simulate metric event processing logic
    
    def create_consumer(self, name: str, stream_id: str,
                     consumer_group: str, processing_mode: ProcessingMode) -> str:
        """Create a stream consumer"""
        consumer_id = f"consumer_{self.next_consumer_id:06d}"
        self.next_consumer_id += 1
        
        consumer = StreamConsumer(
            id=consumer_id,
            name=name,
            stream_id=stream_id,
            consumer_group=consumer_group,
            processing_mode=processing_mode
        )
        
        self.consumers[consumer_id] = consumer
        
        # Start consuming
        asyncio.create_task(self._start_consuming(consumer_id))
        
        return consumer_id
    
    async def _start_consuming(self, consumer_id: str):
        """Start consuming from stream"""
        consumer = self.consumers.get(consumer_id)
        if not consumer:
            return
        
        while consumer.is_active:
            # Get unprocessed events for this stream
            stream_events = [
                event for event in self.events.values()
                if event.stream_id == consumer.stream_id and not event.processed
            ]
            
            if stream_events:
                # Process events based on processing mode
                if consumer.processing_mode == ProcessingMode.AT_LEAST_ONCE:
                    # Process all events
                    for event in stream_events:
                        await self._process_event(event.id)
                        consumer.processed_count += 1
                
                elif consumer.processing_mode == ProcessingMode.AT_MOST_ONCE:
                    # Process events with deduplication
                    processed_keys = set()
                    for event in stream_events:
                        key = f"{event.event_type.value}_{hash(str(event.event_data))}"
                        if key not in processed_keys:
                            await self._process_event(event.id)
                            processed_keys.add(key)
                            consumer.processed_count += 1
            
            await asyncio.sleep(1)  # Polling interval
    
    def create_processor(self, name: str, stream_id: str,
                      processing_function: str) -> str:
        """Create an event processor"""
        processor_id = f"processor_{self.next_processor_id:06d}"
        self.next_processor_id += 1
        
        processor = StreamProcessor(
            id=processor_id,
            name=name,
            stream_id=stream_id,
            processing_function=processing_function
        )
        
        self.processors[processor_id] = processor
        return processor_id
    
    def get_stream_statistics(self) -> Dict[str, Any]:
        """Get stream statistics"""
        total_streams = len(self.streams)
        total_events = len(self.events)
        total_consumers = len(self.consumers)
        total_processors = len(self.processors)
        
        # Stream type distribution
        stream_type_counts = {}
        for stream in self.streams.values():
            stream_type = stream.stream_type.value
            stream_type_counts[stream_type] = stream_type_counts.get(stream_type, 0) + 1
        
        # Event type distribution
        event_type_counts = {}
        for event in self.events.values():
            event_type = event.event_type.value
            event_type_counts[event_type] = event_type_counts.get(event_type, 0) + 1
        
        # Processing statistics
        processed_events = len([e for e in self.events.values() if e.processed])
        failed_events = len([e for e in self.events.values() if e.retry_count >= 3])
        
        return {
            "total_streams": total_streams,
            "total_events": total_events,
            "total_consumers": total_consumers,
            "total_processors": total_processors,
            "stream_type_distribution": stream_type_counts,
            "event_type_distribution": event_type_counts,
            "processing_statistics": {
                "processed_events": processed_events,
                "failed_events": failed_events,
                "success_rate": processed_events / total_events if total_events > 0 else 0
            },
            "consumer_statistics": {
                "total_processed": sum(c.processed_count for c in self.consumers.values()),
                "active_consumers": len([c for c in self.consumers.values() if c.is_active])
            },
            "processor_statistics": {
                "total_processed": sum(p.events_processed for p in self.processors.values()),
                "total_errors": sum(p.errors_count for p in self.processors.values()),
                "active_processors": len([p for p in self.processors.values() if p.is_active])
            }
        }

# Initialize event stream manager
stream_manager = EventStreamManager()

# Create default processors
for stream in stream_manager.streams.values():
    stream_manager.create_processor(
        f"{stream.name} Processor",
        stream.id,
        f"process_{stream.stream_type.value}_events"
    )

# API Endpoints
@app.post("/streams")
async def create_stream(name: str, stream_type: StreamType,
                    topic: str, processing_mode: ProcessingMode):
    """Create an event stream"""
    stream_id = stream_manager.create_stream(name, stream_type, topic, processing_mode)
    return {"stream_id": stream_id, "message": "Stream created successfully"}

@app.get("/streams")
async def list_streams():
    """List all event streams"""
    return {"streams": [stream.dict() for stream in stream_manager.streams.values()]}

@app.post("/streams/{stream_id}/events")
async def publish_event(stream_id: str, event_type: EventType,
                    event_data: Dict[str, Any], partition_key: str = None):
    """Publish an event to stream"""
    event_id = stream_manager.publish_event(stream_id, event_type, event_data, partition_key)
    return {"event_id": event_id, "message": "Event published successfully"}

@app.get("/streams/{stream_id}/events")
async def get_stream_events(stream_id: str, event_type: EventType = None):
    """Get events from stream"""
    events = [
        event for event in stream_manager.events.values()
        if event.stream_id == stream_id
    ]
    
    if event_type:
        events = [e for e in events if e.event_type == event_type]
    
    return {
        "stream_id": stream_id,
        "events": [event.dict() for event in events],
        "count": len(events)
    }

@app.post("/consumers")
async def create_consumer(name: str, stream_id: str,
                     consumer_group: str, processing_mode: ProcessingMode):
    """Create a stream consumer"""
    consumer_id = stream_manager.create_consumer(name, stream_id, consumer_group, processing_mode)
    return {"consumer_id": consumer_id, "message": "Consumer created successfully"}

@app.get("/consumers")
async def list_consumers():
    """List all consumers"""
    return {"consumers": [consumer.dict() for consumer in stream_manager.consumers.values()]}

@app.post("/processors")
async def create_processor(name: str, stream_id: str, processing_function: str):
    """Create an event processor"""
    processor_id = stream_manager.create_processor(name, stream_id, processing_function)
    return {"processor_id": processor_id, "message": "Processor created successfully"}

@app.get("/processors")
async def list_processors():
    """List all processors"""
    return {"processors": [processor.dict() for processor in stream_manager.processors.values()]}

@app.get("/streams/statistics")
async def get_stream_statistics():
    """Get stream statistics"""
    return stream_manager.get_stream_statistics()

# Demo endpoints
@app.post("/demo/event-publishing")
async def event_publishing_demo():
    """Demonstrate event publishing"""
    
    # Get user activity stream
    user_stream = None
    for stream in stream_manager.streams.values():
        if stream.stream_type == StreamType.KAFKA:
            user_stream = stream
            break
    
    if not user_stream:
        return {"error": "User activity stream not found"}
    
    # Publish different types of events
    events_to_publish = [
        {
            "event_type": EventType.USER_EVENT,
            "event_data": {
                "user_id": "user_123",
                "action": "login",
                "timestamp": datetime.now().isoformat(),
                "ip_address": "192.168.1.100"
            }
        },
        {
            "event_type": EventType.USER_EVENT,
            "event_data": {
                "user_id": "user_123",
                "action": "page_view",
                "page": "/dashboard",
                "timestamp": datetime.now().isoformat()
            }
        },
        {
            "event_type": EventType.USER_EVENT,
            "event_data": {
                "user_id": "user_123",
                "action": "purchase",
                "product_id": "prod_456",
                "amount": 99.99,
                "timestamp": datetime.now().isoformat()
            }
        }
    ]
    
    published_events = []
    for event_config in events_to_publish:
        event_id = stream_manager.publish_event(
            user_stream.id,
            event_config["event_type"],
            event_config["event_data"]
        )
        published_events.append({
            "event_id": event_id,
            "event_type": event_config["event_type"].value,
            "event_data": event_config["event_data"]
        })
    
    return {
        "message": "Event publishing demonstration completed",
        "stream_id": user_stream.id,
        "published_events": published_events,
        "total_published": len(published_events)
    }

@app.post("/demo/stream-processing")
async def stream_processing_demo():
    """Demonstrate stream processing"""
    
    # Create a test stream
    test_stream_id = stream_manager.create_stream(
        "Test Processing Stream",
        StreamType.REDIS_STREAMS,
        "test-events",
        ProcessingMode.AT_LEAST_ONCE
    )
    
    # Create processor
    processor_id = stream_manager.create_processor(
        "Test Processor",
        test_stream_id,
        "process_test_events"
    )
    
    # Publish test events
    test_events = [
        {
            "event_type": EventType.SYSTEM_EVENT,
            "event_data": {"metric": "cpu_usage", "value": 75.5}
        },
        {
            "event_type": EventType.BUSINESS_EVENT,
            "event_data": {"order_id": "order_789", "amount": 150.0}
        },
        {
            "event_type": EventType.METRIC_EVENT,
            "event_data": {"metric": "response_time", "value": 250.0}
        }
    ]
    
    published_events = []
    for event_config in test_events:
        event_id = stream_manager.publish_event(
            test_stream_id,
            event_config["event_type"],
            event_config["event_data"]
        )
        published_events.append(event_id)
    
    # Wait for processing
    await asyncio.sleep(3)
    
    # Get processing results
    events = [
        event for event in stream_manager.events.values()
        if event.stream_id == test_stream_id
    ]
    
    processor = stream_manager.processors.get(processor_id)
    
    return {
        "message": "Stream processing demonstration completed",
        "stream_id": test_stream_id,
        "processor_id": processor_id,
        "published_events": published_events,
        "processing_results": {
            "total_events": len(events),
            "processed_events": len([e for e in events if e.processed]),
            "events_processed_by_processor": processor.events_processed if processor else 0
        }
    }

@app.post("/demo/consumer-groups")
async def consumer_groups_demo():
    """Demonstrate consumer groups"""
    
    # Get business events stream
    business_stream = None
    for stream in stream_manager.streams.values():
        if stream.stream_type == StreamType.AWS_KINESIS:
            business_stream = stream
            break
    
    if not business_stream:
        return {"error": "Business events stream not found"}
    
    # Create multiple consumers in same group
    consumer_group = "business-analytics"
    consumers = []
    
    for i in range(3):
        consumer_id = stream_manager.create_consumer(
            f"Business Consumer {i+1}",
            business_stream.id,
            consumer_group,
            ProcessingMode.AT_LEAST_ONCE
        )
        consumers.append(consumer_id)
    
    # Publish business events
    business_events = [
        {
            "event_type": EventType.BUSINESS_EVENT,
            "event_data": {"order_id": f"order_{i}", "amount": 100.0 + i}
        }
        for i in range(10)
    ]
    
    published_events = []
    for event_config in business_events:
        event_id = stream_manager.publish_event(
            business_stream.id,
            event_config["event_type"],
            event_config["event_data"]
        )
        published_events.append(event_id)
    
    # Wait for processing
    await asyncio.sleep(2)
    
    # Get consumer statistics
    consumer_stats = []
    for consumer_id in consumers:
        consumer = stream_manager.consumers.get(consumer_id)
        if consumer:
            consumer_stats.append({
                "consumer_id": consumer_id,
                "name": consumer.name,
                "processed_count": consumer.processed_count,
                "consumer_group": consumer.consumer_group
            })
    
    return {
        "message": "Consumer groups demonstration completed",
        "stream_id": business_stream.id,
        "consumer_group": consumer_group,
        "consumers": consumer_stats,
        "published_events": len(published_events),
        "total_processed": sum(stat["processed_count"] for stat in consumer_stats)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Event Streaming",
        "event_types": [t.value for t in EventType],
        "stream_types": [s.value for s in StreamType],
        "processing_modes": [m.value for m in ProcessingMode],
        "endpoints": {
            "streams": {
                "create": "POST /streams",
                "list": "GET /streams",
                "publish_event": "POST /streams/{stream_id}/events",
                "get_events": "GET /streams/{stream_id}/events"
            },
            "consumers": {
                "create": "POST /consumers",
                "list": "GET /consumers"
            },
            "processors": {
                "create": "POST /processors",
                "list": "GET /processors"
            },
            "statistics": "GET /streams/statistics"
        },
        "demo": {
            "event_publishing": "/demo/event-publishing",
            "stream_processing": "/demo/stream-processing",
            "consumer_groups": "/demo/consumer-groups"
        },
        "features": [
            "Multiple stream types support",
            "Event publishing and consuming",
            "Consumer group management",
            "Event processors",
            "Processing mode guarantees",
            "Real-time processing",
            "Event replay capabilities",
            "Stream monitoring"
        ],
        "streaming_concepts": {
            "events": "Immutable records of what happened",
            "streams": "Ordered, replayable sequence of events",
            "producers": "Applications that publish events",
            "consumers": "Applications that process events",
            "topics": "Named categories for events"
        },
        "processing_guarantees": {
            "at_least_once": "Each event processed at least once",
            "at_most_once": "Each event processed at most once",
            "exactly_once": "Each event processed exactly once"
        },
        "streaming_platforms": {
            "kafka": "Distributed streaming platform",
            "redis_streams": "In-memory streaming",
            "aws_kinesis": "Managed streaming service",
            "rabbitmq": "Message broker with streaming"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
