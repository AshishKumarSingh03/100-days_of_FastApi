# Day 060 - Tasks

## Task 1: Strategy Pattern

Implement interchangeable strategies:
1. Define strategy interface
2. Create 3 concrete strategies
3. Context class to use strategies
4. Switch strategies at runtime

---

## Task 2: Payment Strategies

Real-world strategy example:
1. Credit card, PayPal, Crypto payments
2. Each with different validation
3. Different fee calculations
4. Select based on user preference

---

## Task 3: Observer Pattern

Build event system:
1. Event emitter class
2. Subscribe/unsubscribe methods
3. Multiple observers
4. Notify all on event

---

## Task 4: Pub/Sub System

Publish-subscribe implementation:
1. Topics/channels
2. Subscribers per topic
3. Publish to topic
4. Async notification

---

## Task 5: Event Bus

Centralized event bus:
1. Singleton event bus
2. Type-safe events
3. Middleware for events
4. Error handling in observers

---

## 🧪 Assignment

Build **Event-Driven Notification System**:

**Requirements:**
- Strategy pattern for notification channels:
  - Email (SMTP)
  - SMS (Twilio-like)
  - Push (Firebase-like)
  - Slack webhook
- Observer pattern for subscribers:
  - User preferences determine channels
  - Subscribe to different event types
  - Unsubscribe functionality
- Event bus architecture:
  - Typed events with payloads
  - Async event handling
  - Retry failed notifications
  - Dead letter queue for failures
- Priority system:
  - Urgent: All channels immediately
  - Normal: Preferred channel only
  - Low: Batch and send later

**Example usage:**
```python
# Setup
event_bus = EventBus.get_instance()
event_bus.subscribe("order.*", EmailSubscriber())
event_bus.subscribe("order.shipped", SMSSubscriber())

# Publish event
await event_bus.publish("order.shipped", {
    "order_id": 123,
    "user_id": 456,
    "tracking": "XYZ789"
})
```

---

## 🚀 Advanced Challenge

1. **Event Sourcing**: Store all events, rebuild state
2. **CQRS**: Separate write/read models with events
3. **Saga Pattern**: Coordinate long-running processes
4. **Event Streaming**: Kafka-like event log

**Next Day:** Decorator & Adapter Patterns
