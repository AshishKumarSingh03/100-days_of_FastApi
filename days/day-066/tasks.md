# Day 066 - Tasks

## Task 1: API Gateway Basics

Build simple gateway:
1. Route requests to services
2. Handle timeouts
3. Error handling
4. Return proper status codes

---

## Task 2: Service Discovery

Dynamic service location:
1. Service registry
2. Register on startup
3. Deregister on shutdown
4. Gateway queries registry

---

## Task 3: Circuit Breaker Gateway

Add resilience:
1. Circuit breaker per service
2. Fail fast when open
3. Fallback responses
4. Recovery testing

---

## Task 4: Distributed Tracing

Trace across services:
1. Generate trace ID
2. Propagate in headers
3. Log trace ID in each service
4. Correlate logs

---

## Task 5: Health Aggregation

Monitor all services:
1. Health endpoint per service
2. Gateway aggregates health
3. Dependency health
4. Degraded states

---

## 🧪 Assignment

Build **Microservices E-Commerce Platform**:

**Requirements:**
- Separate services:
  - User Service (authentication, profiles)
  - Product Service (catalog, inventory)
  - Order Service (order management)
  - Payment Service (payment processing)
  - Notification Service (emails, SMS)
- API Gateway:
  - Routes to correct service
  - Request/response transformation
  - Authentication at gateway
  - Rate limiting
  - Caching
- Inter-service communication:
  - REST APIs (synchronous)
  - Event bus (asynchronous)
  - gRPC for performance-critical
- Resilience patterns:
  - Circuit breakers between services
  - Retry with backoff
  - Bulkheads (isolate failures)
  - Timeout policies
- Observability:
  - Centralized logging
  - Distributed tracing
  - Metrics collection
  - Health dashboards

---

## 🚀 Advanced Challenge

1. **gRPC Integration**: Protocol buffers
2. **Service Mesh**: Istio/Linkerd concepts
3. **Chaos Engineering**: Inject failures
4. **Blue-Green Deployment**: Zero-downtime updates

**Next Day:** Security Best Practices
