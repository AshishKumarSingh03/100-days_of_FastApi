# Day 085 - Monitoring & Logging Stack

🎯 **Objective**
Implement comprehensive monitoring, logging, and observability for production FastAPI applications.

📚 **Concepts Covered**
- Prometheus metrics collection
- Grafana dashboards
- ELK Stack (Elasticsearch, Logstash, Kibana)
- Distributed tracing with Jaeger
- Custom metrics and alerts
- Log aggregation strategies
- Performance monitoring

## Implementation

**Prometheus Metrics:**
```python
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Histogram, Gauge
import time

# Define custom metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency in seconds',
    ['method', 'endpoint'],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
)

ACTIVE_CONNECTIONS = Gauge(
    'active_database_connections',
    'Number of active database connections'
)

# Middleware for metrics
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    # Record metrics
    duration = time.time() - start_time
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    REQUEST_LATENCY.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)
    
    return response

# Setup Prometheus endpoint
from prometheus_client import generate_latest, CONTENT_TYPE

@app.get("/metrics")
async def get_metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE
    )

# Auto-instrumentation
Instrumentator().instrument(app).expose(app)
```

**Structured Logging:**
```python
import structlog
import logging

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.dev.set_exc_info,
        structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S", utc=False),
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    logger.info(
        "Fetching user",
        user_id=user_id,
        action="get_user"
    )
    
    user = await get_user_from_db(user_id)
    
    logger.info(
        "User fetched successfully",
        user_id=user_id,
        duration_ms=user.response_time
    )
    
    return user
```

🔍 **Real-World Context**
Production observability, incident response, performance optimization, SLA monitoring, debugging distributed systems
