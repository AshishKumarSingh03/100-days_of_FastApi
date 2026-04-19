# Day 058 - Tasks

## Task 1: Basic Service Layer

Create service class:
1. Inject repository via DI
2. Implement business logic method
3. Handle not found errors
4. Return DTOs instead of models

---

## Task 2: Service Dependencies

Multiple service dependencies:
1. UserService needs EmailService
2. OrderService needs UserService + ProductService
3. Proper DI setup
4. Test dependency graph

---

## Task 3: Business Rules Validation

Implement business logic:
1. Check constraints before action
2. Raise custom exceptions
3. Transaction rollback on failure
4. Log business rule violations

---

## Task 4: Event Emission

Emit domain events:
1. After successful operation
2. Include relevant context
3. Async event publishing
4. Decouple side effects

---

## Task 5: Service Testing

Unit test services:
1. Mock repositories
2. Test business rules
3. Verify interactions
4. Test error scenarios

---

## 🧪 Assignment

Build **Complete Service Layer**:

**Requirements:**
- Services for all domain entities:
  - UserService (registration, profile, auth)
  - ProductService (CRUD, inventory, pricing)
  - OrderService (placement, fulfillment, cancellation)
  - PaymentService (processing, refunds)
- Business rule validation in each service
- Service-to-service communication
- Event emission on state changes
- Comprehensive error handling
- Full test coverage

**Error Hierarchy:**
```python
class DomainException(Exception):
    pass

class NotFoundError(DomainException):
    pass

class BusinessRuleError(DomainException):
    pass

class ValidationError(DomainException):
    pass

class ConflictError(DomainException):
    pass
```

---

## 🚀 Advanced Challenge

1. **Saga Orchestration**: Multi-service transactions
2. **Event Sourcing**: State from events
3. **CQRS Implementation**: Separate command/query services
4. **Circuit Breaker**: Between services

**Next Day:** Factory Pattern & Dependency Injection
