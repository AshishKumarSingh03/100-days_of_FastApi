# Day 065 - Tasks

## Task 1: Simple Event Bus

Build in-memory event bus:
1. Singleton event bus
2. Subscribe/unsubscribe
3. Publish to handlers
4. Async event handling

---

## Task 2: Domain Events

Define domain events:
1. Base event class
2. Specific event types
3. Event serialization
4. Event store interface

---

## Task 3: Event Handlers

Create event handlers:
1. Multiple handlers per event
2. Error handling per handler
3. Retry failed handlers
4. Handler ordering

---

## Task 4: Event Persistence

Store events:
1. Event store table
2. Append-only log
3. Query events by type/aggregate
4. Rebuild state from events

---

## Task 5: Outbox Pattern

Reliable event publishing:
1. Store events in DB transaction
2. Background publisher
3. At-least-once delivery
4. Idempotency handling

---

## 🧪 Assignment

Build **E-Commerce Event System**:

**Requirements:**
- Event types:
  - User events (created, updated, deleted)
  - Order events (created, paid, shipped, cancelled)
  - Product events (created, updated, out_of_stock)
  - Payment events (processed, failed, refunded)
- Event processors:
  - Email notifications
  - SMS notifications
  - Analytics tracking
  - Inventory updates
  - Fraud detection
  - Recommendation engine
- Event sourcing:
  - Store all events
  - Rebuild aggregates from events
  - Event versioning
  - Snapshotting for performance
- CQRS implementation:
  - Write model (commands)
  - Read model (projections)
  - Separate databases
  - Eventual consistency
- Saga orchestration:
  - Order fulfillment saga
  - Payment processing saga
  - Refund processing saga

**Example saga:**
```python
class OrderFulfillmentSaga:
    async def execute(self, order_id: int):
        try:
            # Step 1: Reserve inventory
            await self.inventory.reserve_items(order_id)
            
            # Step 2: Process payment
            await self.payment.charge(order_id)
            
            # Step 3: Ship order
            await self.shipping.create_shipment(order_id)
            
            # Step 4: Mark as complete
            await self.orders.mark_completed(order_id)
            
        except Exception as e:
            # Compensating transactions
            await self.compensate(order_id)
            raise
```

---

## 🚀 Advanced Challenge

1. **Kafka Integration**: Real event streaming
2. **Dead Letter Queue**: Handle poison messages
3. **Event Replay**: Reprocess historical events
4. **Schema Registry**: Event schema evolution

**Next Day:** Microservices Communication Patterns
