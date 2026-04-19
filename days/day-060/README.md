# Day 060 - Strategy & Observer Patterns

🎯 **Objective**
Learn behavioral patterns for flexible algorithms and event-driven architectures.

📚 **Concepts Covered**
- Strategy pattern for interchangeable algorithms
- Observer pattern for event handling
- Publish-subscribe systems
- Event buses
- Decoupling components
- Dynamic behavior changes

🧠 **Theory**

## Implementation

**Strategy Pattern:**
```python
from abc import ABC, abstractmethod

class PaymentStrategy(ABC):
    @abstractmethod
    async def process_payment(self, amount: float) -> bool:
        pass

class CreditCardPayment(PaymentStrategy):
    async def process_payment(self, amount: float) -> bool:
        # Process credit card payment
        return True

class PayPalPayment(PaymentStrategy):
    async def process_payment(self, amount: float) -> bool:
        # Process PayPal payment
        return True

class CryptoPayment(PaymentStrategy):
    async def process_payment(self, amount: float) -> bool:
        # Process crypto payment
        return True

class PaymentContext:
    def __init__(self, strategy: PaymentStrategy):
        self._strategy = strategy
    
    def set_strategy(self, strategy: PaymentStrategy):
        self._strategy = strategy
    
    async def pay(self, amount: float) -> bool:
        return await self._strategy.process_payment(amount)

# Usage
context = PaymentContext(CreditCardPayment())
await context.pay(100.0)

# Switch strategy at runtime
context.set_strategy(PayPalPayment())
await context.pay(50.0)
```

**Observer Pattern:**
```python
class EventListener:
    def update(self, event: str, data: dict):
        pass

class EmailNotificationListener(EventListener):
    def update(self, event: str, data: dict):
        if event == "order.created":
            self.send_order_email(data)
    
    def send_order_email(self, data: dict):
        # Send email
        pass

class SMSNotificationListener(EventListener):
    def update(self, event: str, data: dict):
        if event == "order.shipped":
            self.send_sms(data)

class EventEmitter:
    def __init__(self):
        self.listeners = []
    
    def subscribe(self, listener: EventListener):
        self.listeners.append(listener)
    
    def unsubscribe(self, listener: EventListener):
        self.listeners.remove(listener)
    
    def notify(self, event: str, data: dict):
        for listener in self.listeners:
            listener.update(event, data)

# Usage
emitter = EventEmitter()
emitter.subscribe(EmailNotificationListener())
emitter.subscribe(SMSNotificationListener())

# Trigger event
emitter.notify("order.created", {"order_id": 123})
```

🔍 **Real-World Context**
Payment processing, notification systems, analytics tracking, audit logging, real-time updates
