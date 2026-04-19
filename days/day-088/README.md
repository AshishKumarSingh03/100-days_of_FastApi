# Day 088 - Gunicorn + Uvicorn Deployment Setup

## **Objective**
Master production deployment of FastAPI applications using Gunicorn WSGI server with Uvicorn workers for optimal performance and reliability.

## **Concepts Covered**
- WSGI vs ASGI servers
- Gunicorn configuration
- Uvicorn worker processes
- Process management
- Performance tuning
- Graceful shutdowns
- Monitoring and logging
- Production best practices

## **Implementation**

**Gunicorn Configuration File:**
```python
# gunicorn.conf.py
import multiprocessing
import os

# Server socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
preload_app = True
timeout = 30
keepalive = 2

# Logging
accesslog = "/var/log/gunicorn/access.log"
errorlog = "/var/log/gunicorn/error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "fastapi_app"

# Server mechanics
daemon = False
pidfile = "/var/run/gunicorn/gunicorn.pid"
user = "www-data"
group = "www-data"
tmp_upload_dir = None

# SSL
keyfile = None
certfile = None
```

**Systemd Service File:**
```ini
# /etc/systemd/system/fastapi.service
[Unit]
Description=FastAPI Gunicorn Daemon
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/fastapi-app
Environment=PATH=/opt/fastapi-app/venv/bin
EnvironmentFile=/opt/fastapi-app/.env
ExecStart=/opt/fastapi-app/venv/bin/gunicorn -c gunicorn.conf.py main:app
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

**Docker Deployment:**
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start Gunicorn
CMD ["gunicorn", "-c", "gunicorn.conf.py", "main:app"]
```

**Docker Compose:**
```yaml
# docker-compose.yml
version: '3.8'

services:
  fastapi:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/fastapi
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
    restart: unless-stopped
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '1'
          memory: 512M
        reservations:
          cpus: '0.5'
          memory: 256M

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=fastapi
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl
    depends_on:
      - fastapi
    restart: unless-stopped

volumes:
  postgres_data:
```

**Performance Monitoring:**
```python
# monitoring.py
import psutil
import time
from prometheus_client import Counter, Histogram, Gauge, start_http_server

# Metrics
REQUEST_COUNT = Counter('fastapi_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('fastapi_request_duration_seconds', 'Request duration')
ACTIVE_CONNECTIONS = Gauge('fastapi_active_connections', 'Active connections')
MEMORY_USAGE = Gauge('fastapi_memory_usage_bytes', 'Memory usage')

def setup_monitoring():
    """Setup Prometheus metrics"""
    start_http_server(8001)
    
    # Update system metrics
    while True:
        MEMORY_USAGE.set(psutil.virtual_memory().used)
        time.sleep(5)
```

## **Real-World Context**
Production web servers, high-traffic APIs, enterprise deployments, container orchestration, microservices infrastructure

## **Performance Benefits**
- Multiple worker processes handle concurrent requests
- Uvicorn provides async support
- Gunicorn manages process lifecycle
- Graceful restarts maintain availability
- Resource limits prevent memory leaks
